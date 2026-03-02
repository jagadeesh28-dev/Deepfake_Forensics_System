from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from app.database import Base

class MediaTimelineEvent(Base):
    __tablename__ = "media_timeline_events"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, index=True, nullable=False)
    media_hash_sha256 = Column(String, index=True, nullable=True) # Optional earlier in pipeline
    
    event_type = Column(String, nullable=False) # e.g. UPLOAD, AI_ANALYSIS_COMPLETED
    event_label = Column(String, nullable=False) # "Media uploaded by victim"
    event_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    actor_role = Column(String, nullable=False) # SYSTEM | VICTIM | ADMIN | REVIEWER
    actor_id = Column(String, nullable=True) # Email or ID
    
    source_table = Column(String, nullable=True) # Reference
    source_record_id = Column(String, nullable=True) # Reference
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
