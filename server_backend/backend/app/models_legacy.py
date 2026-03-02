from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

# Case model moved to app/models/case.py
# Keeping this comment for reference of old structure

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"))
    reviewer_name = Column(String)
    decision = Column(String)
    remarks = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())

    case = relationship("Case", back_populates="reviews")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    # __table_args__ = {"extend_existing": True} # Removing potential cache issue

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, ForeignKey("cases.case_id"))
    action = Column(String)
    performed_by = Column(String)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    details = Column(String, nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    case = relationship("Case", back_populates="audit_logs")

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    name = Column(String, nullable=True)
    password_hash = Column(String)
    role = Column(String)  # "admin" or "reviewer"
    skills = Column(Text, nullable=True)  # JSON string array
    is_active = Column(Boolean, default=False)
    must_reset_password = Column(Boolean, default=True)
    activation_token = Column(String, nullable=True)
    token_expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)

class OTPVerification(Base):
    __tablename__ = "otp_verification"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    otp_hash = Column(String)
    expires_at = Column(DateTime(timezone=True))
    verified = Column(Boolean, default=False)

class OTP(Base):
    __tablename__ = "otp_requests"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True)
    email = Column(String, index=True)
    otp = Column(String)
    expires_at = Column(DateTime)
    verified = Column(Boolean, default=False)
    attempts = Column(Integer, default=0)