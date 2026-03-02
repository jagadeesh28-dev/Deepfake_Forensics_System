from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class TakedownRequest(Base):
    """
    Represents an actionable takedown package generated for a specific platform.
    Requires explicit human approval to submit. Emphasizes evidence-bound requests without auto-firing platforms.
    """
    __tablename__ = "takedown_requests"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"), index=True, nullable=False)
    
    # "TELEGRAM" | "INSTAGRAM" | "WHATSAPP" | "ADULT_SITE"
    platform = Column(String, nullable=False)
    
    # "DRAFTED" | "READY_FOR_SUBMISSION" | "SUBMITTED" | "ACKNOWLEDGED" | "REJECTED"
    status = Column(String, default="DRAFTED", nullable=False)
    
    submitted_by = Column(Integer, nullable=True) # Admin/Reviewer ID who clicked Submit
    submitted_at = Column(DateTime, nullable=True)
    platform_reference_id = Column(String, nullable=True) # e.g. receipt number
    
    created_at = Column(DateTime, default=func.now())
    
    # Enforce one takedown request per case per platform unless explicitly modeled otherwise (for simplicity here)
    __table_args__ = (UniqueConstraint('case_id', 'platform', name='uq_case_platform_takedown'),)
