from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db import get_db
from app.models import User, OTPVerification
from app.utils.jwt import create_access_token, get_current_user
from app.utils.email import send_email
from passlib.context import CryptContext
from datetime import datetime, timedelta
import random
import secrets

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

class LoginRequest(BaseModel):
    email: str
    password: str

class OTPRequest(BaseModel):
    email: str

class OTPVerify(BaseModel):
    email: str
    otp: str

def is_email_verified(email: str, db: Session) -> bool:
    """Check if email has been verified with OTP recently"""
    # Check if there's a verified OTP record for this email within the last 24 hours
    recent_verification = db.query(OTPVerification).filter(
        OTPVerification.email == email,
        OTPVerification.verified == True,
        OTPVerification.expires_at > datetime.utcnow() - timedelta(hours=24)
    ).first()

    return recent_verification is not None

@router.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):
    """Generic login endpoint - validates credentials and returns token."""
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not pwd_context.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Check if account is active
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account not activated")

    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()

    # Create JWT token
    token_data = {
        "sub": str(user.id),  # Use user ID as subject
        "role": user.role,
        "email": user.email
    }
    access_token = create_access_token(token_data)

    return {
        "access_token": access_token,
        "role": user.role,
        "must_reset_password": bool(user.must_reset_password)
    }


@router.post("/login/admin")
def admin_login(data: LoginRequest, db: Session = Depends(get_db)):
    """Admin-specific login: enforces role==admin and is_active"""
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not pwd_context.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Ensure role and active
    if getattr(user, "role", "").lower() != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account not activated")

    user.last_login = datetime.utcnow()
    db.commit()

    token_data = {"sub": str(user.id), "role": "ADMIN", "email": user.email}
    access_token = create_access_token(token_data)

    return {"access_token": access_token, "role": "ADMIN"}


@router.post("/login/reviewer")
def reviewer_login(data: LoginRequest, db: Session = Depends(get_db)):
    """Reviewer-specific login: enforces role==reviewer and is_active"""
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not pwd_context.verify(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if getattr(user, "role", "").lower() != "reviewer":
        raise HTTPException(status_code=403, detail="Reviewer access required")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account not activated")

    user.last_login = datetime.utcnow()
    db.commit()

    token_data = {"sub": str(user.id), "role": "REVIEWER", "email": user.email}
    access_token = create_access_token(token_data)

    return {"access_token": access_token, "role": "REVIEWER"}

@router.post("/send-otp")
def send_otp(data: OTPRequest, db: Session = Depends(get_db)):
    """Send OTP for authentication"""
    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))

    # Hash the OTP for storage
    otp_hash = pwd_context.hash(otp)

    # Set expiry (10 minutes from now)
    expires_at = datetime.utcnow() + timedelta(minutes=10)

    # Store OTP in database (delete any existing for this email)
    db.query(OTPVerification).filter(OTPVerification.email == data.email).delete()
    db.commit()

    otp_record = OTPVerification(
        email=data.email,
        otp_hash=otp_hash,
        expires_at=expires_at,
        verified=False
    )
    db.add(otp_record)
    db.commit()

    # Send OTP via email (for now, just print it)
    try:
        send_email(
            to_email=data.email,
            subject="Your OTP for Deepfake Shield",
            body=f"Your OTP is: {otp}\n\nThis OTP will expire in 10 minutes."
        )
    except Exception as e:
        print(f"Email sending failed: {e}")
        # For development, print the OTP
        print(f"OTP for {data.email}: {otp}")

    return {"message": "OTP sent successfully"}

@router.post("/verify-otp")
def verify_otp(data: OTPVerify, db: Session = Depends(get_db)):
    """Verify OTP"""
    # Get the latest OTP record for this email
    otp_record = db.query(OTPVerification).filter(
        OTPVerification.email == data.email,
        OTPVerification.expires_at > datetime.utcnow(),
        OTPVerification.verified == False
    ).order_by(OTPVerification.id.desc()).first()

    if not otp_record:
        raise HTTPException(status_code=400, detail="OTP not found or expired")

    # Verify OTP
    if not pwd_context.verify(data.otp, otp_record.otp_hash):
        raise HTTPException(status_code=400, detail="Invalid OTP")

    # Mark as verified
    otp_record.verified = True
    db.commit()

    return {"verified": True, "message": "OTP verified successfully"}

@router.get("/me")
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return {
        "email": current_user.email,
        "role": current_user.role,
        "user_id": current_user.id,
        "is_active": current_user.is_active,
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
        "must_reset_password": current_user.must_reset_password
    }

@router.post("/activate")
def activate_account(token: str, db: Session = Depends(get_db)):
    if not token:
        raise HTTPException(status_code=400, detail="Activation token required")

    user = db.query(User).filter(User.activation_token == token).first()
    if not user:
        raise HTTPException(status_code=400, detail="Invalid activation token")

    # Check if token is expired
    if datetime.utcnow() > user.token_expires_at:
        raise HTTPException(status_code=400, detail="Activation token expired")

    # Activate account
    user.is_active = True
    user.activation_token = None  # Invalidate token
    user.token_expires_at = None
    db.commit()

    return {"message": "Account activated"}