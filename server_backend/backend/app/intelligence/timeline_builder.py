from sqlalchemy.orm import Session
from app.models.timeline import MediaTimelineEvent

def get_case_timeline(db: Session, case_id: str):
    """
    Fetches the deterministic chronological timeline of evidence for a given case.
    Strictly orders by timestamp ascending (narrative flow).
    """
    events = db.query(MediaTimelineEvent).filter(
        MediaTimelineEvent.case_id == case_id
    ).order_by(MediaTimelineEvent.event_timestamp.asc()).all()
    
    timeline = []
    for evt in events:
        timeline.append({
            "timestamp": evt.event_timestamp.isoformat(),
            "event_type": evt.event_type,
            "title": format_title(evt.event_type),
            "description": evt.event_label,
            "actor": evt.actor_role,
            "media_hash": evt.media_hash_sha256,
            "evidence_reference": evt.source_table + ":" + evt.source_record_id if evt.source_table and evt.source_record_id else None
        })
        
    return timeline

def format_title(event_type: str) -> str:
    mapping = {
        "UPLOAD": "Media Uploaded",
        "AI_ANALYSIS_COMPLETED": "AI Forensic Analysis Completed",
        "ORIGIN_DETECTED": "Media Origin Intelligence Detected",
        "REUPLOAD_DETECTED": "Media Re-upload Detected",
        "REVIEW_ASSIGNED": "Reviewer Assigned",
        "REVIEW_DECISION_SUBMITTED": "Reviewer Decision Submitted",
        "VICTIM_CONSENT_SENT": "Victim Consent Required",
        "VICTIM_CONSENT_CONFIRMED": "Victim Consent Confirmed",
        "COMPLAINT_GENERATED": "Legal Complaint Generated",
        "CASE_CLOSED": "Case Officially Closed",
        "MEDIA_DELETED": "Physical Media Deleted"
    }
    return mapping.get(event_type, event_type)
