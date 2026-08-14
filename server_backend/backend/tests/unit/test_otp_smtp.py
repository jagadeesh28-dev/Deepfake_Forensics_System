import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

#!/usr/bin/env python3
"""
OTP & SMTP Testing Script
Tests the SMTP configuration with new password and OTP generation/verification
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random
import smtplib
from email.mime.text import MIMEText

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
from app.db import SessionLocal
from app.models import OTPVerification
from passlib.context import CryptContext

# Initialize
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
db = SessionLocal()

def test_smtp_connection():
    """Test SMTP connection with new credentials"""
    print("\n" + "="*60)
    print("🔍 Testing SMTP Connection")
    print("="*60)
    print(f"SMTP Host: {SMTP_HOST}")
    print(f"SMTP Port: {SMTP_PORT}")
    print(f"SMTP User: {SMTP_USER}")
    print(f"SMTP Password: {'*' * len(SMTP_PASSWORD) if SMTP_PASSWORD else 'NOT SET'}")
    
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        print("✅ TLS connection established")
        
        server.login(SMTP_USER, SMTP_PASSWORD)
        print("✅ Authentication successful")
        
        server.quit()
        print("✅ SMTP Connection test PASSED\n")
        return True
    except Exception as e:
        print(f"❌ SMTP Connection test FAILED: {e}\n")
        return False

def generate_new_otp():
    """Generate a new OTP"""
    print("="*60)
    print("🔐 Generating New OTP")
    print("="*60)
    
    otp = str(random.randint(100000, 999999))
    print(f"Generated OTP: {otp}")
    return otp

def test_otp_storage(email: str, otp: str):
    """Test OTP storage in database"""
    print("\n" + "="*60)
    print("💾 Testing OTP Storage")
    print("="*60)
    
    try:
        # Hash the OTP
        otp_hash = pwd_context.hash(otp)
        expires_at = datetime.utcnow() + timedelta(minutes=5)
        
        # Delete existing OTP for this email
        db.query(OTPVerification).filter(OTPVerification.email == email).delete()
        db.commit()
        print(f"✅ Cleared existing OTPs for {email}")
        
        # Store new OTP
        otp_record = OTPVerification(
            email=email,
            otp_hash=otp_hash,
            expires_at=expires_at,
            verified=False
        )
        db.add(otp_record)
        db.commit()
        
        print(f"✅ OTP stored in database")
        print(f"   Email: {email}")
        print(f"   Expires at: {expires_at}")
        print(f"   Verified: False")
        return True
    except Exception as e:
        print(f"❌ OTP storage failed: {e}")
        return False

def send_otp_email(email: str, otp: str):
    """Send OTP via email"""
    print("\n" + "="*60)
    print("📧 Sending OTP Email")
    print("="*60)
    print(f"Recipient: {email}")
    
    msg = MIMEText(
        f"""
Your OTP Code: {otp}

This OTP is valid for 5 minutes.
Do NOT share this code with anyone.

Deepfake Shield Team
Generated at: {datetime.utcnow().isoformat()}
"""
    )
    
    msg["Subject"] = "Deepfake Shield – OTP Verification"
    msg["From"] = SMTP_USER
    msg["To"] = email
    
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        print(f"✅ OTP email sent successfully\n")
        return True
    except Exception as e:
        print(f"❌ OTP email sending failed: {e}")
        print(f"⚠️  OTP for {email}: {otp}\n")
        return False

def verify_otp(email: str, otp: str):
    """Test OTP verification"""
    print("="*60)
    print("🔑 Testing OTP Verification")
    print("="*60)
    
    try:
        # Get the latest OTP record
        otp_record = db.query(OTPVerification).filter(
            OTPVerification.email == email,
            OTPVerification.expires_at > datetime.utcnow(),
            OTPVerification.verified == False
        ).order_by(OTPVerification.id.desc()).first()
        
        if not otp_record:
            print(f"❌ OTP not found or expired")
            return False
        
        print(f"✅ OTP record found")
        
        # Verify OTP
        if not pwd_context.verify(otp, otp_record.otp_hash):
            print(f"❌ OTP verification failed: Invalid OTP")
            return False
        
        print(f"✅ OTP verified successfully")
        
        # Mark as verified
        otp_record.verified = True
        db.commit()
        
        print(f"✅ OTP marked as verified in database\n")
        return True
    except Exception as e:
        print(f"❌ OTP verification failed: {e}\n")
        return False

def main():
    """Run all tests"""
    print("\n" + "█"*60)
    print("█ DEEPFAKE SHIELD - OTP & SMTP TEST SUITE")
    print("█"*60)
    
    # Test 1: SMTP Connection
    smtp_ok = test_smtp_connection()
    if not smtp_ok:
        print("⚠️  SMTP connection failed. Continuing with other tests...")
    
    # Test 2: Generate OTP
    otp = generate_new_otp()
    
    # Test 3: Store OTP in database
    test_email = "jagadeeshking28@gmail.com"
    storage_ok = test_otp_storage(test_email, otp)
    
    # Test 4: Send OTP email
    if smtp_ok:
        email_ok = send_otp_email(test_email, otp)
    else:
        print("\n📧 Skipping email test due to SMTP connection failure")
        email_ok = False
    
    # Test 5: Verify OTP
    verify_ok = verify_otp(test_email, otp)
    
    # Summary
    print("\n" + "█"*60)
    print("█ TEST SUMMARY")
    print("█"*60)
    print(f"✅ SMTP Connection:   {'PASSED' if smtp_ok else 'FAILED'}")
    print(f"✅ OTP Generation:    PASSED")
    print(f"✅ OTP Storage:       {'PASSED' if storage_ok else 'FAILED'}")
    print(f"✅ OTP Email:         {'PASSED' if email_ok else 'FAILED'}")
    print(f"✅ OTP Verification:  {'PASSED' if verify_ok else 'FAILED'}")
    print("█"*60 + "\n")
    
    # Close database
    db.close()

if __name__ == "__main__":
    main()
