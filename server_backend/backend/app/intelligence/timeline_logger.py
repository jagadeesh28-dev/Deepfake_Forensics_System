from sqlalchemy.orm import Session
from app.models.timeline import MediaTimelineEvent
from app.models.case import Case

def log_event(db: Session, case_id: str, event_type: str, event_label: str, actor_role: str,
              media_hash_sha256: str = None, actor_id: str = None, source_table: str = None, source_record_id: str = None):
    """
    Safely append a new timeline event. If the case is closed, block all events EXCEPT MEDIA_DELETED.
    """
    try:
        # Immutability Check
        case = db.query(Case).filter(Case.case_id == case_id).first()
        if case and case.status == "CLOSED" and event_type not in ["MEDIA_DELETED", "CASE_CLOSED"]:
            print(f"[Timeline Logger] Blocked logging {event_type} for {case_id}: Case is CLOSED.")
            return

        event = MediaTimelineEvent(
            case_id=case_id,
            media_hash_sha256=media_hash_sha256,
            event_type=event_type,
            event_label=event_label,
            actor_role=actor_role,
            actor_id=actor_id,
            source_table=source_table,
            source_record_id=source_record_id
        )
        db.add(event)
        db.commit()
    except Exception as e:
        print(f"[Timeline Logger] Error logging event {event_type} for {case_id}: {e}")
        db.rollback()
