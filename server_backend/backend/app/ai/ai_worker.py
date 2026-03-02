from app.ai.hash_tracker import sha256_hash, perceptual_hash
from app.ai.image_analyzer import analyze_image
from app.ai.video_analyzer import analyze_video
from app.ai.origin_tracker import update_origin_intelligence
from app.database import SessionLocal
from app.models.ai_analysis import AIAnalysis
from app.ai.content_classifier import classify_content
from app.ai.external_discovery import run_external_discovery
from app.intelligence.timeline_logger import log_event
import imagehash
import traceback

def compute_phash_distance(db, new_phash_str):
    if not new_phash_str:
        return None
    
    try:
        new_hash = imagehash.hex_to_hash(new_phash_str)
    except Exception:
        return None

    min_distance = None
    existing_analyses = db.query(AIAnalysis).filter(AIAnalysis.phash.isnot(None), AIAnalysis.phash != new_phash_str).all()
    
    for analysis in existing_analyses:
        try:
            h = imagehash.hex_to_hash(analysis.phash)
            distance = new_hash - h
            if min_distance is None or distance < min_distance:
                min_distance = distance
        except Exception:
            continue
            
    return min_distance

def run_ai_pipeline(case_id: str, path: str, media_type: str):
    db = SessionLocal()
    try:
        print(f"[AI Worker] Starting AI pipeline for {case_id} ({media_type}) at {path}")
        
        # 1. Transition to RUNNING
        analysis = db.query(AIAnalysis).filter(AIAnalysis.case_id == case_id).first()
        if not analysis:
            print(f"[AI Worker] AI Analysis record for {case_id} not found in PENDING state.")
            return

        analysis.processing_status = "RUNNING"
        db.commit()

        # 2. Extract features & Hash
        sha = sha256_hash(path)
        phash = perceptual_hash(path) if media_type == "image" else None

        if media_type == "image":
            result = analyze_image(path)
        elif media_type == "video":
            result = analyze_video(path)
        else:
            print(f"[AI Worker] Unsupported media type: {media_type}")
            analysis.processing_status = "FAILED"
            db.commit()
            return

        # 3. Compute pHash distance
        phash_distance = compute_phash_distance(db, phash)
        
        # Phase 5: Content Classification & Risk Fusion
        face_count = result.get("face_count", 0)
        content_res = classify_content(path, face_count)
        
        deepfake_prob = result.get("deepfake_probability")
        if deepfake_prob is None:
            deepfake_prob = result.get("tamper_score", 0.0)
            
        sexual_prob = content_res.get("sexual_probability", 0.0)
        
        # Risk Fusion Logic
        if deepfake_prob >= 0.7 and sexual_prob >= 0.75:
            risk_level = "CRITICAL"
            priority_score = 100
        elif sexual_prob >= 0.75:
            risk_level = "HIGH"
            priority_score = 80
        elif deepfake_prob >= 0.7:
            risk_level = "MEDIUM"
            priority_score = 60
        else:
            risk_level = "LOW"
            priority_score = 30

        # 4. Update and COMPLETE
        analysis.sha256 = sha
        analysis.phash = phash
        analysis.deepfake_probability = result.get("deepfake_probability")
        analysis.tamper_score = result.get("tamper_score")
        analysis.face_count = result.get("face_count")
        analysis.frame_count = result.get("frame_count")
        analysis.confidence = result.get("confidence")
        analysis.classification = result.get("classification")

        analysis.inference_mode = result.get("inference_mode", "fallback")
        analysis.model_name = result.get("model_name", "xception")
        analysis.model_version = result.get("model_version", "fallback-v1")
        analysis.phash_distance_from_known = phash_distance
        
        # New Risk Fields
        analysis.content_type = content_res.get("content_type", "NON_SEXUAL")
        analysis.sexual_probability = sexual_prob
        analysis.risk_level = risk_level
        analysis.priority_score = priority_score
        analysis.content_model_name = content_res.get("content_model_name", "hybrid-mock-classifier")
        analysis.content_model_version = content_res.get("content_model_version", "v1.0")
        
        analysis.processing_status = "COMPLETED"
        
        db.commit()
        print(f"[AI Worker] AI Analysis for case {case_id} completed successfully.")
        
        if analysis.inference_mode == "fallback":
            log_event(db, case_id, "AI_ANALYSIS_COMPLETED", "AI Forensic Analysis Completed (FALLBACK ENGINE SUBSTITUTED)", "SYSTEM", sha, source_table="ai_analysis", source_record_id=str(analysis.id))
        else:
            log_event(db, case_id, "AI_ANALYSIS_COMPLETED", "AI Forensic Analysis Completed", "SYSTEM", sha, source_table="ai_analysis", source_record_id=str(analysis.id))
            
        log_event(db, case_id, "RISK_CLASSIFIED", f"Risk Level Assigned: {risk_level}", "SYSTEM", sha, source_table="ai_analysis", source_record_id=str(analysis.id))
        
        # 5. Background Origin Intelligence Engine
        try:
            update_origin_intelligence(db, case_id, sha, phash)
            print(f"[AI Worker] Origin Intelligence synced for {case_id}.")
        except Exception as e:
            print(f"[AI Worker] Origin Intelligence failed (non-fatal): {e}")
            traceback.print_exc()
            
        # 6. Global External Discovery Engine (Phase 6)
        try:
            found_external = run_external_discovery(case_id, sha, phash, db)
            print(f"[AI Worker] External Discovery completed. Found: {found_external}")
            
            # TRIGGER PHASE 6 ACCELERATION RULES
            if found_external and analysis.risk_level == "CRITICAL":
                analysis.external_escalation = True
                db.commit()
                log_event(db, case_id, "EXTERNAL_ORIGIN_ESCALATION_TRIGGERED", "EMERGENCY PRIORITY: Threat detected natively circulating on public OSINT spheres. Priority escalated to MAXIMUM. Fast-tracking takedown preparation and notifying admins.", "SYSTEM", sha, source_table="ai_analysis", source_record_id=str(analysis.id))
                
        except Exception as e:
            print(f"[AI Worker] External Discovery failed (non-fatal): {e}")
            traceback.print_exc()

        
    except Exception as e:
        db.rollback()
        err_msg = traceback.format_exc()
        print(f"[AI Worker] Pipeline failed for {case_id}: {e}")
        print(err_msg)
        with open("ai_crash.log", "w") as f:
            f.write(err_msg)
        
        try:
            # Attempt to set to FAILED
            analysis = db.query(AIAnalysis).filter(AIAnalysis.case_id == case_id).first()
            if analysis:
                analysis.processing_status = "FAILED"
                db.commit()
        except Exception:
            db.rollback()
            
    finally:
        db.close()
