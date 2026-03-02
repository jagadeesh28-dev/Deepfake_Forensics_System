import datetime
from sqlalchemy.orm import Session
from app.models.external_origin import ExternalOriginEvent
from app.models.timeline import MediaTimelineEvent
from app.external.instagram_discovery import _mock_instagram_query
from app.external.whatsapp_discovery import _mock_whatsapp_query

def _mock_telegram_query(sha256: str, phash: str) -> dict | None:
    """
    Mocks interrogating a public Telegram channel OSINT archive using hash lookup.
    Never scrapes raw data, relies exclusively on pre-indexed B2B lookup signals.
    """
    if not sha256 or not phash:
        return None
        
    # Deterministic mock: Let's pretend any hash starting with 'a' or 'b' or 'c' was found on Telegram
    if (sha256.lower().startswith('a') or sha256.lower().startswith('b') or sha256.lower().startswith('c')) or \
       (phash.lower().startswith('a') or phash.lower().startswith('b') or phash.lower().startswith('c')):
        return {
            "platform": "TELEGRAM",
            "source_url": "t.me/public_archive_bot/msg_1294812",
            "first_seen_at": datetime.datetime.utcnow() - datetime.timedelta(days=3),
            "confidence_level": "HIGH",
            "discovery_method": "OSINT_INDEX_API"
        }
    return None

def _mock_adult_index_query(sha256: str, phash: str) -> dict | None:
    """
    Mocks interrogating a DMCA-friendly adult content index database.
    Only permitted to return public domain index locations based strictly on hash vectors.
    """
    if not sha256 or not phash:
        return None
        
    # Deterministic mock: let's pretend any hash starting with 'd' or 'e' or 'f' was found on an Adult Site
    if (sha256.lower().startswith('d') or sha256.lower().startswith('e') or sha256.lower().startswith('f')) or \
       (phash.lower().startswith('d') or phash.lower().startswith('e') or phash.lower().startswith('f')):
        return {
            "platform": "ADULT_SITE",
            "source_url": "https://adult-index-osint.example.com/item/891234",
            "first_seen_at": datetime.datetime.utcnow() - datetime.timedelta(hours=14),
            "confidence_level": "HIGH",
            "discovery_method": "DMCA_FINGERPRINT_DB"
        }
    return None

def run_external_discovery(case_id: str, sha256: str, phash: str, db: Session) -> bool:
    """
    Executes the legal External Origin Discovery checks.
    
    Args:
        case_id: The ID of the current case tracking this file.
        sha256: Full file duplicate hash
        phash: Visual similarity hash
        db: SQLAlchemy session
        
    Returns:
        bool: True if AT LEAST ONE external origin was found, False otherwise.
    """
    found_external = False
    
    # Check if we already cached this specific SH256 recently so we don't spam the OSINT API
    existing = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=sha256).first()
    if existing:
        # We ALREADY know this is circulating externally based on a prior case upload.
        # We just need to log the timeline event for THIS case.
        _log_discovery_timeline(case_id, existing.platform, existing.source_url, "CACHE_HIT", db, event_type="EXTERNAL_REUPLOAD_DETECTED")
        return True

    results = []
    
    # 1. Telegram Check
    tg_res = _mock_telegram_query(sha256, phash)
    if tg_res:
        results.append(tg_res)
        
    # 2. Adult Index Check
    adult_res = _mock_adult_index_query(sha256, phash)
    if adult_res:
        results.append(adult_res)
        
    # 3. Instagram Check
    ig_res = _mock_instagram_query(sha256, phash)
    if ig_res:
        results.append(ig_res)
        
    # 4. WhatsApp Check
    wa_res = _mock_whatsapp_query(sha256, None, None)
    if wa_res:
        results.append(wa_res)
        
    # Process findings
    for res in results:
        # Enforce idempotency: prevent duplicate events on retries
        existing_event = db.query(ExternalOriginEvent).filter_by(
            media_hash_sha256=sha256,
            platform=res["platform"],
            source_url=res["source_url"]
        ).first()
        
        if existing_event:
            continue
            
        found_external = True
        
        event = ExternalOriginEvent(
            media_hash_sha256=sha256,
            media_phash=phash,
            platform=res["platform"],
            source_url=res["source_url"],
            first_seen_at=res["first_seen_at"],
            confidence_level=res["confidence_level"],
            discovery_method=res["discovery_method"],
            evidence_type=res.get("evidence_type", "HASH")
        )
        db.add(event)
        
        # Log timeline event against this specific case
        _log_discovery_timeline(case_id, res["platform"], res["source_url"], res["discovery_method"], db)

    if found_external:
        db.commit()

    return found_external

def _log_discovery_timeline(case_id: str, platform: str, source_url: str, method: str, db: Session, event_type: str = "EXTERNAL_ORIGIN_DETECTED"):
    existing_tl = db.query(MediaTimelineEvent).filter(
        MediaTimelineEvent.case_id == case_id,
        MediaTimelineEvent.event_type == event_type,
        MediaTimelineEvent.event_label.like(f"%detected on {platform}%")
    ).first()
    
    if existing_tl:
        return

    timeline_event = MediaTimelineEvent(
        case_id=case_id,
        event_type=event_type,
        actor_role="SYSTEM",
        event_label=f"Media presence detected on {platform} via {method}",
        source_table="external_origin_events"
    )
    db.add(timeline_event)
