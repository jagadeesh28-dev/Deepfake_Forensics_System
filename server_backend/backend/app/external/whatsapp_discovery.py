import datetime

def _mock_whatsapp_query(sha256: str, source_meta: dict = None, victim_decl: dict = None) -> dict | None:
    """
    Mocks origin tracking for WhatsApp forwards based on safe heuristics:
    Compression artifacts, transcoder signatures, and victim-provided screenshots.
    Since WA is E2E encrypted, this is always a PROBABLE correlation with MEDIUM confidence.
    """
    if not sha256:
        return None
        
    if sha256.startswith("wa_fw"):
        return {
            "platform": "WHATSAPP",
            "source_url": "WhatsApp Network (E2E Encrypted)",
            "first_seen_at": datetime.datetime.utcnow() - datetime.timedelta(days=1),
            "confidence_level": "MEDIUM",
            "discovery_method": "METADATA_AND_VICTIM_REPORTS",
            "evidence_type": "METADATA_AND_VICTIM_DECLARATION"
        }
        
    return None
