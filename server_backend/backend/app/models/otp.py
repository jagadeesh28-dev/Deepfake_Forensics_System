from sqlalchemy import Column, Integer, String, DateTime, Boolean
from app.database import Base
from datetime import datetime


class OTP(Base):
    __tablename__ = "otp_requests"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True)
    email = Column(String, index=True)
    otp = Column(String)
    expires_at = Column(DateTime)
    verified = Column(Boolean, default=False)
    attempts = Column(Integer, default=0)