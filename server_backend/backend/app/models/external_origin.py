from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class ExternalOriginEvent(Base):
    """
    Records an external discovery of media on public Telegram channels or adult sites safely.
    Acts as an append-only, immutable forensic ledger of where else content was spotted.
    No PII or private scraping allowed. Just Hash to Hash compliance checks.
    """
    __tablename__ = "external_origin_events"
    __table_args__ = (UniqueConstraint('media_hash_sha256', 'platform', 'source_url', name='uq_media_platform_url'),)

    id = Column(Integer, primary_key=True, index=True)
    media_hash_sha256 = Column(String, index=True) # Direct join key for fast lookup across cases by hash, not just ID
    media_phash = Column(String, index=True)
    
    platform = Column(String, nullable=False) # "TELEGRAM" | "ADULT_SITE" | "INSTAGRAM" | "WHATSAPP"
    source_url = Column(String, nullable=False) # e.g. t.me/public_channel/123
    
    first_seen_at = Column(DateTime) # Extracted from the external platform
    confidence_level = Column(String, default="HIGH") # "HIGH" | "MEDIUM" | "LOW"
    discovery_method = Column(String, nullable=False) # e.g. "OSINT_INDEX_API"
    evidence_type = Column(String, default="HASH") # "HASH" | "PHASH" | "METADATA" | "VICTIM_DECLARATION"
    
    created_at = Column(DateTime, default=func.now())

    # Note: We index primarily on sha256 because one external finding applies to ALL matching uploads identically.
