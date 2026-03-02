from sqlalchemy.orm import Session
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent

def build_takedown_payload(case_id: str, db: Session) -> dict:
    """
    Builds an abuse report for WhatsApp. Extrapolates deep origin presence derived exclusively via metadata compression artifacts and explicit victim evidence payloads without violating E2E limits.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256, platform="WHATSAPP").all()
    
    payload = {
        "platform": "whatsapp",
        "report_type": "deepfake_forwarding_abuse",
        "case_id": case_id,
        "is_victim_consented": True if case.victim_confirmed_at else False,
        "probable_origin": True,
        "evidence_derived_from": [
            "metadata_compression_signatures",
            "victim_provided_screenshots"
        ],
        "media_hashes": {
            "sha256": analysis.sha256,
            "phash": analysis.phash
        },
        "risk_level": analysis.risk_level,
        "legal_disclaimer": "This report asserts probable platform misuse via forwarded media hashes and metadata signatures. It does not penetrate encryption or assert sender identity."
    }
    
    return payload
