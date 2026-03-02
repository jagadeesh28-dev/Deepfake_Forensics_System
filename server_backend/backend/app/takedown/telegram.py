from sqlalchemy.orm import Session
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent
from app.models.timeline import MediaTimelineEvent
import json

def build_takedown_payload(case_id: str, db: Session) -> dict:
    """
    Builds a platform-specific complaint package for Telegram.
    Focuses on public channel broadcasting rules and attaches explicit bot/channel references.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256, platform="TELEGRAM").all()
    timeline = db.query(MediaTimelineEvent).filter_by(case_id=case_id).all()
    
    urls = [ev.source_url for ev in external_events]
    
    payload = {
        "platform": "TELEGRAM",
        "action": "DMCA_AND_PRIVACY_TAKEDOWN",
        "case_reference": case_id,
        "victim_consent_verified": True if case.victim_confirmed_at else False,
        "consent_timestamp": str(case.victim_confirmed_at) if case.victim_confirmed_at else None,
        "target_urls": urls,
        "media_fingerprints": {
            "sha256": analysis.sha256,
            "phash": analysis.phash
        },
        "ai_forensics_summary": {
            "risk_level": analysis.risk_level,
            "deepfake_probability": analysis.deepfake_probability,
            "sexual_probability": analysis.sexual_probability
        },
        "timeline_excerpt": [
            f"[{t.created_at}] {t.event_type}: {t.event_label}" for t in timeline if "EXTERNAL" in t.event_type or "CRITICAL" in t.event_label
        ],
        "legal_disclaimer": "This requested takedown is based on forensic media hashing and confirmed victim consent verified by our platform. It does not assert original authorship but requests immediate removal under privacy and anti-abuse policies."
    }
    
    return payload
