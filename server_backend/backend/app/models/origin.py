from sqlalchemy import Column, Integer, String, DateTime, JSON
from datetime import datetime
from app.database import Base

class MediaOriginIntelligence(Base):
    __tablename__ = "media_origin_intelligence"

    id = Column(Integer, primary_key=True, index=True)
    
    # Exact hash match index
    media_hash_sha256 = Column(String, unique=True, index=True, nullable=False)
    
    # Perceptual hash for near-duplicate scanning
    media_phash = Column(String, index=True, nullable=True)
    
    # Immutable anchor point matching logic
    first_seen_case_id = Column(String, nullable=False)
    first_seen_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Tracking variables (Mutable)
    reuse_count = Column(Integer, default=0, nullable=False)
    linked_case_ids = Column(JSON, default=list, nullable=False)
    phash_similarity_scores = Column(JSON, default=dict, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
