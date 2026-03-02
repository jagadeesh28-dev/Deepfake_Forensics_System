from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy import case, func

class AIAnalysis(Base):
    __tablename__ = "ai_analysis"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"), unique=True, index=True)
    
    sha256 = Column(String, index=True, nullable=True)
    phash = Column(String, index=True, nullable=True)
    
    deepfake_probability = Column(Float, nullable=True)  # Used for images
    tamper_score = Column(Float, nullable=True)  # Used for videos
    
    face_count = Column(Integer, nullable=True)
    frame_count = Column(Integer, nullable=True)
    
    confidence = Column(String, nullable=True)  # "HIGH", "MEDIUM"
    classification = Column(String, nullable=True)  # "REAL", "UNCERTAIN", "DEEPFAKE"
    
    # Forensic reproducible metadata
    model_name = Column(String, default="xception", nullable=True)
    model_version = Column(String, default="ffpp-v1", nullable=True)
    inference_mode = Column(String, nullable=True)  # "full" | "fallback"
    processing_status = Column(String, default="PENDING")  # PENDING | RUNNING | COMPLETED | FAILED
    phash_distance_from_known = Column(Integer, nullable=True)
    
    # Phase 5: Hybrid Sexual Deepfake Risk Engine
    content_type = Column(String, default="NON_SEXUAL", nullable=True) # "SEXUAL", "NON_SEXUAL", "UNCERTAIN"
    sexual_probability = Column(Float, nullable=True)
    risk_level = Column(String, default="LOW", nullable=True) # "LOW", "MEDIUM", "HIGH", "CRITICAL"
    priority_score = Column(Integer, default=30, nullable=True)
    
    content_model_name = Column(String, default="clip-nsfw-heuristic", nullable=True)
    content_model_version = Column(String, default="v1.0", nullable=True)
    
    # Reviewer Override
    reviewer_override_content_type = Column(String, nullable=True)
    reviewer_override_reason = Column(String, nullable=True)
    
    # Phase 6: External Discovery
    external_escalation = Column(Boolean, default=False, nullable=True)
    
    @hybrid_property
    def effective_priority(self):
        base = self.priority_score if self.priority_score is not None else 30
        return base + (50 if self.external_escalation else 0)

    @effective_priority.expression
    def effective_priority(cls):
        return func.coalesce(cls.priority_score, 30) + case((cls.external_escalation == True, 50), else_=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    case = relationship("Case", back_populates="ai_analysis")
