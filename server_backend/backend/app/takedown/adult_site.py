from sqlalchemy.orm import Session
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent

def build_takedown_payload(case_id: str, db: Session) -> dict:
    """
    Builds a DMCA-style takedown for Adult Sites using explicit copyright + privacy baselines.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256, platform="ADULT_SITE").all()
    
    urls = [ev.source_url for ev in external_events]
    
    payload = {
        "platform": "ADULT_SITE",
        "action": "DMCA_PRIVACY_TAKEDOWN",
        "case_id": case_id,
        "victim_authorization_on_file": True if case.victim_confirmed_at else False,
        "target_infringing_urls": urls,
        "media_fingerprints": {
            "sha256": analysis.sha256,
            "phash": analysis.phash
        },
        "ai_risk_assessment": {
            "risk_level": analysis.risk_level,
            "is_manipulated": (analysis.deepfake_probability or 0.0) > 0.5,
            "is_sexual": (analysis.sexual_probability or 0.0) > 0.5
        },
        "legal_disclaimer": "This constitutes a formal takedown request regarding severe privacy violations involving manipulated media. We attest under penalty of perjury that we are authorized to act on behalf of the victim."
    }
    
    return payload
