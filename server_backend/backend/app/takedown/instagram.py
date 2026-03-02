from sqlalchemy.orm import Session
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent
from app.models.timeline import MediaTimelineEvent

def build_takedown_payload(case_id: str, db: Session) -> dict:
    """
    Builds a platform-specific complaint package for Instagram (Meta).
    Focuses on deepfake privacy violations and impersonation reports referencing public URLs.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256, platform="INSTAGRAM").all()
    
    urls = [ev.source_url for ev in external_events]
    
    payload = {
        "platform_target": "META_INSTAGRAM",
        "report_type": "PRIVACY_VIOLATION_AND_IMPERSONATION",
        "external_routing_id": case_id,
        "consent_on_file": True if case.victim_confirmed_at else False,
        "public_reels_or_posts": urls,
        "evidentiary_hashes": {
            "sha256": analysis.sha256,
            "perceptual_hash": analysis.phash
        },
        "ai_risk_assessment": {
            "is_manipulated_media": (analysis.deepfake_probability or 0.0) > 0.5,
            "is_non_consensual_intimate": (analysis.sexual_probability or 0.0) > 0.5,
            "overall_threat": analysis.risk_level
        },
        "legal_disclaimer": "This submission relies on deterministic hash matching and user-provided consent strictly to flag terms-of-service violations involving manipulated media. We do not transmit PII without secondary subpoena."
    }
    
    return payload
