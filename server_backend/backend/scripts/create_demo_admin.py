#!/usr/bin/env python3
"""Create a demo admin user and seed a case, then print a JWT for testing."""
import os
from app.database import SessionLocal, engine
from app.models import User
from app.models.case import Case
from app.utils.jwt import create_access_token
from passlib.context import CryptContext

pwd = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

def main():
    db = SessionLocal()
    try:
        admin_email = os.getenv("DEMO_ADMIN_EMAIL", "admin@example.com")
        admin = db.query(User).filter(User.email == admin_email).first()
        if not admin:
            print(f"Creating admin user: {admin_email}")
            admin = User(
                email=admin_email,
                name="Admin",
                password_hash=pwd.hash("password123"),
                role="admin",
                is_active=True,
                must_reset_password=False,
            )
            db.add(admin)
            db.commit()
            db.refresh(admin)
        else:
            print(f"Admin already exists: {admin_email} (id={admin.id})")

        # Seed a case if none exist
        case = db.query(Case).first()
        if not case:
            print("Seeding a sample case")
            c = Case(case_id="CASE-001", email="test@example.com", filename="test.mp4", status="SUBMITTED")
            db.add(c)
            db.commit()
            db.refresh(c)
            print(f"Created case id={c.id} case_id={c.case_id}")
        else:
            print(f"Existing case found: {case.case_id} (id={case.id})")

        # Create JWT token
        token = create_access_token({"sub": str(admin.id), "role": admin.role, "email": admin.email})
        print("\nAdmin JWT (use as Authorization: Bearer <token>):\n")
        print(token)
    finally:
        db.close()

if __name__ == "__main__":
    main()
