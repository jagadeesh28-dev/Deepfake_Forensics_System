import os
import json
import zipfile
import shutil
from sqlalchemy.orm import Session
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent
from app.models.timeline import MediaTimelineEvent
from app.agents.complaint import TelegramTakedownAgent

# Import adapters
from app.takedown import telegram, instagram, whatsapp, adult_site

def build_evidence_bundle(case_id: str, db: Session, target_platforms: list) -> str:
    """
    Orchestrates assembling the payloads and zipping the evidence folder at /evidence/{case_id}/takedown_bundle.zip.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    if not case:
        raise ValueError("Case not found")
        
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    
    # Setup directories
    base_dir = f"evidence/{case_id}"
    os.makedirs(base_dir, exist_ok=True)
    temp_dir = f"{base_dir}/temp_bundle"
    os.makedirs(temp_dir, exist_ok=True)
    
    try:
        # 1. Hashes
        with open(f"{temp_dir}/hashes.json", "w") as f:
            json.dump({"sha256": analysis.sha256, "phash": analysis.phash}, f, indent=2)
            
        # 2. AI Summary
        with open(f"{temp_dir}/ai_summary.json", "w") as f:
            json.dump({
                "risk_level": analysis.risk_level,
                "deepfake_prob": analysis.deepfake_probability,
                "sexual_prob": analysis.sexual_probability,
                "tamper_score": analysis.tamper_score,
                "effective_priority": getattr(analysis, "effective_priority", analysis.priority_score)
            }, f, indent=2)
            
        # 3. Timeline
        timeline = db.query(MediaTimelineEvent).filter_by(case_id=case_id).order_by(MediaTimelineEvent.created_at.asc()).all()
        # Ensure we only dump what's necessary and safe since timeline objects aren't strictly dicts
        timeline_data = []
        for t in timeline:
            timeline_data.append({
                "timestamp": str(t.created_at),
                "event_type": t.event_type,
                "event_label": t.event_label,
                "actor": t.actor_role
            })
        with open(f"{temp_dir}/timeline.json", "w") as f:
            json.dump(timeline_data, f, indent=2)
            
        # 4. External Origins
        external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256).all()
        ext_data = []
        for ev in external_events:
            ext_data.append({
                "platform": ev.platform,
                "url": ev.source_url,
                "first_seen": str(ev.first_seen_at),
                "confidence": ev.confidence_level,
                "evidence_type": getattr(ev, "evidence_type", "HASH")
            })
        with open(f"{temp_dir}/external_origin.json", "w") as f:
            json.dump(ext_data, f, indent=2)
            
        # 5. Platforms Payloads
        payloads = {}
        for p in target_platforms:
            if p == "TELEGRAM":
                payloads["TELEGRAM"] = telegram.build_takedown_payload(case_id, db)
            elif p == "INSTAGRAM":
                payloads["INSTAGRAM"] = instagram.build_takedown_payload(case_id, db)
            elif p == "WHATSAPP":
                payloads["WHATSAPP"] = whatsapp.build_takedown_payload(case_id, db)
            elif p == "ADULT_SITE":
                payloads["ADULT_SITE"] = adult_site.build_takedown_payload(case_id, db)
        
        with open(f"{temp_dir}/platform_payloads.json", "w") as f:
            json.dump(payloads, f, indent=2)
            
        # 6. PDF Generation (using existing complaint engine)
        try:
            agent = TelegramTakedownAgent()
            pdf_path = agent.generate_report(case, []) # We pass empty reviews list for now or adapt if needed
            if os.path.exists(pdf_path):
                shutil.copy(pdf_path, f"{temp_dir}/complaint.pdf")
                # Remove from root to keep it clean
                os.remove(pdf_path)
        except Exception as e:
            print(f"Warning: Failed to generate or bundle PDF: {e}")
            
        # Zip it up
        zip_path = f"{base_dir}/takedown_bundle.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, temp_dir)
                    zipf.write(file_path, arcname)
                    
        return zip_path
        
    finally:
        # Cleanup temp dir
        shutil.rmtree(temp_dir, ignore_errors=True)

