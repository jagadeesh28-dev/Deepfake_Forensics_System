from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
import os

from app.database import get_db
from app.models import OTP
from app.utils.email import send_otp_email

router = APIRouter(prefix="/api/otp", tags=["OTP"])

@router.post("/send")
def send_otp(data: dict, db: Session = Depends(get_db)):
    email = data.get("email")

    if not email:
        raise HTTPException(status_code=400, detail="Email required")

    otp = str(random.randint(100000, 999999))

    record = OTP(
        email=email,
        otp=otp,
        attempts=0,
        verified=False,
        expires_at=datetime.utcnow() + timedelta(minutes=5)
    )

    try:
        db.add(record)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="OTP storage failed")

    # 2️⃣ Then try sending email
    send_otp_email(email, otp)

    response = {"success": True, "message": "OTP sent successfully"}
    
    # In DEMO_MODE, include the OTP code for testing
    demo_mode = os.getenv("DEMO_MODE", "false").lower() in ("1", "true", "yes")
    if demo_mode:
        response["otp_code"] = otp
    
    return response

@router.post("/verify")
def verify_otp(data: dict, db: Session = Depends(get_db)):
    email = data.get("email")
    otp = data.get("otp")

    record = db.query(OTP).filter(
        OTP.email == email,
        OTP.otp == otp,
        OTP.expires_at > datetime.utcnow()
    ).first()

    if not record:
        raise HTTPException(status_code=400, detail="Invalid OTP")

    record.verified = True
    db.commit()

    return {"verified": True}