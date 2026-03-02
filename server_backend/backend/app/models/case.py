from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Case(Base):
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, unique=True, index=True)
    email = Column(String)
    filename = Column(String)
    assigned_reviewer = Column(String, nullable=True)
    assigned_reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String, default="Submitted") # UPLOADED, UNDER_REVIEW, AWAITING_VICTIM_CONFIRMATION, CONFIRMED, REJECTED, CLOSED
    reviewer_decision = Column(String, nullable=True) # VIOLATION, SAFE, PENDING
    victim_confirmation_token = Column(String, nullable=True)
    victim_confirmed_at = Column(DateTime, nullable=True)
    closed_at = Column(DateTime, nullable=True)
    complaint_file_path = Column(String, nullable=True) # Path to generated PDF

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    reviews = relationship("Review", back_populates="case")
    audit_logs = relationship("AuditLog", back_populates="case")
    ai_analysis = relationship("AIAnalysis", back_populates="case", uselist=False)
