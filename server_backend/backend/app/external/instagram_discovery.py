import datetime

def _mock_instagram_query(sha256: str, phash: str) -> dict | None:
    """
    Mocks interrogating a public Instagram post/reel index using hash lookup.
    Never scrapes raw data or private accounts. Relies on OSINT APIs indexing public reels.
    """
    if not sha256 and not phash:
        return None
        
    # Mock SHA256 Exact Match
    if sha256 and sha256.startswith("ig_exact"):
        return {
            "platform": "INSTAGRAM",
            "source_url": "https://instagram.com/p/mocked_public_post",
            "first_seen_at": datetime.datetime.utcnow() - datetime.timedelta(days=2),
            "confidence_level": "HIGH",
            "discovery_method": "PUBLIC_REEL_INDEX_API",
            "evidence_type": "HASH"
        }
        
    # Mock pHash Similarity Match
    if phash and phash.startswith("ig_sim"):
        return {
            "platform": "INSTAGRAM",
            "source_url": "https://instagram.com/reels/mocked_public_reel",
            "first_seen_at": datetime.datetime.utcnow() - datetime.timedelta(hours=14),
            "confidence_level": "MEDIUM",
            "discovery_method": "REVERSE_IMAGE_OSINT",
            "evidence_type": "PHASH"
        }
        
    return None
