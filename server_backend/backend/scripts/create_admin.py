#!/usr/bin/env python3
"""
Admin user creation script for Deepfake Shield
Creates the default admin user if it doesn't exist
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db import SessionLocal, engine
from app.models import Base, User
from passlib.context import CryptContext

# Create tables
Base.metadata.create_all(bind=engine)

def create_admin_user():
    """Create the default admin user"""
    pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

    db = SessionLocal()
    try:
        # Check if admin user already exists
        admin = db.query(User).filter(User.email == "admin@deepfakeshield.local").first()
        if admin:
            print("Admin user already exists!")
            print(f"Email: {admin.email}")
            print(f"Role: {admin.role}")
            print(f"Active: {admin.is_active}")
            return

        # Create admin user
        admin = User(
            email="admin@deepfakeshield.local",
            password_hash=pwd_context.hash("Admin@123"),
            role="ADMIN",
            is_active=True,
            must_reset_password=False
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("✅ Admin user created successfully!")
        print(f"Email: {admin.email}")
        print(f"Password: Admin@123")
        print(f"Role: {admin.role}")
        print(f"ID: {admin.id}")

    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("Creating admin user for Deepfake Shield...")
    create_admin_user()
    print("Done!")