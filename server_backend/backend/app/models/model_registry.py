from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime
from app.database import Base

class AIModelRegistry(Base):
    __tablename__ = "ai_model_registry"

    id = Column(Integer, primary_key=True, index=True)
    
    # Model Identity
    model_name = Column(String, index=True, nullable=False)
    model_version = Column(String, unique=True, index=True, nullable=False)
    training_dataset = Column(String, nullable=False)
    
    # Integrity & Security
    model_hash = Column(String, unique=True, nullable=False) # SHA256 of the physical .pt file
    
    # Benchmark Metrics
    accuracy = Column(Float, nullable=False)
    recall = Column(Float, nullable=False)
    fpr = Column(Float, nullable=False)
    roc_auc = Column(Float, nullable=False)
    
    # Audit & Status
    benchmark_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_active = Column(Boolean, default=False, nullable=False) # MUST BE EXPLICITLY ACTIVATED
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
