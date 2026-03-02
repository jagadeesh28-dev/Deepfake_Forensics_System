from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db import get_db
from app.models import User
from app.models.case import Case
from app.utils.jwt import require_admin
from passlib.context import CryptContext
from typing import List, Optional
from datetime import datetime
import os
import json
import logging
from sqlalchemy.exc import IntegrityError
from app.intelligence.timeline_logger import log_event

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
logger = logging.getLogger(__name__)


class CreateReviewerRequest(BaseModel):
    email: str
    name: Optional[str] = None
    skills: Optional[List[str]] = None


class ToggleResponse(BaseModel):
    id: int
    email: str
    is_active: bool


class AssignPayload(BaseModel):
    reviewer_id: Optional[int] = None


@router.get("/reviewers")
def list_reviewers(q: Optional[str] = Query(None), skill: Optional[str] = Query(None), admin=Depends(require_admin), db: Session = Depends(get_db)):
    """List reviewer accounts. Supports optional search (`q`) and skill filter."""
    query = db.query(User).filter(User.role.ilike("reviewer"))
    if q:
        like_q = f"%{q}%"
        query = query.filter((User.email.ilike(like_q)) | (User.name.ilike(like_q)))
    users = query.all()
    result = []
    for u in users:
        skills = None
        if getattr(u, "skills", None):
            try:
                skills = json.loads(u.skills)
            except Exception:
                skills = None
        if skill:
            if not skills or skill.lower() not in [s.lower() for s in skills]:
                continue
        result.append({
            "id": u.id,
            "email": u.email,
            "name": getattr(u, "name", None),
            "role": u.role,
            "is_active": bool(u.is_active),
            "skills": skills,
            "created_at": getattr(u, "created_at", None),
        })
    return result


@router.post("/reviewers", status_code=201)
def create_reviewer(data: CreateReviewerRequest, admin=Depends(require_admin), db: Session = Depends(get_db)):
    """Create a reviewer account. In demo mode returns a temporary password for initial login.

    Logs payload and errors for reliable debugging and returns clear messages.
    """
    payload = data.dict()
    logger.info("Create reviewer called with payload: %s", payload)

    email = (data.email or "").strip().lower()
    if not email or "@" not in email:
        logger.warning("Invalid email provided: %s", data.email)
        raise HTTPException(status_code=400, detail="Valid email required")

    # Check pre-existence
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        logger.info("Attempt to create duplicate reviewer: %s", email)
        raise HTTPException(status_code=400, detail="Reviewer already exists")

    # Generate temporary password
    import secrets as _secrets
    temp_password = _secrets.token_urlsafe(8)
    if not temp_password:
        logger.error("Password generation failed for: %s", email)
        raise HTTPException(status_code=500, detail="Failed to generate password")

    try:
        password_hash = pwd_context.hash(temp_password)
    except Exception as e:
        logger.exception("Password hashing failed for %s: %s", email, e)
        raise HTTPException(status_code=500, detail="Failed to hash password")

    skills_json = None
    if data.skills:
        try:
            skills_json = json.dumps(data.skills)
        except Exception:
            skills_json = None

    new_reviewer = User(
        email=email,
        name=data.name,
        password_hash=password_hash,
        role="reviewer",
        is_active=True,
        must_reset_password=True,
        skills=skills_json,
    )

    # Insert user and commit; catch DB integrity errors
    try:
        db.add(new_reviewer)
        db.commit()
        db.refresh(new_reviewer)
    except IntegrityError as e:
        db.rollback()
        logger.warning("Database integrity error creating reviewer %s: %s", email, e)
        raise HTTPException(status_code=400, detail="Reviewer already exists")
    except Exception as e:
        db.rollback()
        logger.exception("Unexpected DB error creating reviewer %s: %s", email, e)
        raise HTTPException(status_code=500, detail="Failed to create reviewer")

    # Send activation email with temporary password.
    from app.utils.email import send_email

    subject = "Reviewer Account Activated – Morph-Guard"
    body = (
        f"Hello,\n\n"
        f"Your reviewer account has been created by the Admin.\n\n"
        f"Login Email: {new_reviewer.email}\n"
        f"Temporary Password: {temp_password}\n\n"
        "Login URL:\nhttp://localhost:3000/reviewer/login\n\n"
        "Please log in and change your password immediately.\n\n"
        "— Morph-Guard Cyber Forensics"
    )

    sent = False
    try:
        sent = send_email(new_reviewer.email, subject, body)
    except Exception as e:
        logger.exception("SMTP send raised exception for %s: %s", new_reviewer.email, e)

    # STRICT: Rollback if email fails (unless demo mode is active and explicitly allows it)
    demo_mode = os.getenv("DEMO_MODE", "false").lower() in ("1", "true", "yes")

    if not sent:
        if demo_mode:
            logger.warning("SMTP failed in DEMO mode for %s, user created anyway.", new_reviewer.email)
        else:
            # STRICT RULE: Rollback user creation
            db.delete(new_reviewer)
            db.commit()
            logger.error("Failed to send activation email to %s. Rolling back user creation.", new_reviewer.email)
            raise HTTPException(status_code=500, detail="Failed to send activation email. Reviewer not created.")

    response = {"email": new_reviewer.email, "id": new_reviewer.id}
    
    # Return password ONLY in Demo Mode to facilitate testing/dev
    if demo_mode:
        response["temporary_password"] = temp_password

    logger.info("Reviewer created: %s (id=%s)", new_reviewer.email, new_reviewer.id)
    return response


@router.patch("/reviewers/{reviewer_id}/toggle")
def toggle_reviewer(reviewer_id: int = Path(..., ge=1), admin=Depends(require_admin), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == reviewer_id, User.role.ilike("reviewer")).first()
    if not user:
        raise HTTPException(status_code=404, detail="Reviewer not found")
    user.is_active = not bool(user.is_active)
    db.commit()
    return {"id": user.id, "email": user.email, "is_active": bool(user.is_active)}


@router.post("/cases/{case_id}/assign")
def assign_case(case_id: int = Path(..., ge=1), payload: AssignPayload | None = None, admin=Depends(require_admin), db: Session = Depends(get_db)):
    """Assign a case to a reviewer by reviewer_id. Updates case status to ASSIGNED."""
    reviewer_id = None
    if payload:
        reviewer_id = payload.reviewer_id

    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # If reviewer_id is null/None, unassign
    if reviewer_id is None:
        case.assigned_reviewer = None
        case.assigned_reviewer_id = None
        case.status = "SUBMITTED"
        case.updated_at = datetime.utcnow()
        db.commit()
        return {"status": "unassigned", "case_id": case_id, "reviewer_id": None}
    else:
        reviewer = db.query(User).filter(User.id == reviewer_id, User.role.ilike("reviewer")).first()
        if not reviewer:
            raise HTTPException(status_code=404, detail="Reviewer not found")
        if not reviewer.is_active:
            raise HTTPException(status_code=400, detail="Reviewer is disabled and cannot be assigned")
            
        if case.assigned_reviewer_id is not None and case.assigned_reviewer_id != reviewer_id:
            raise HTTPException(status_code=400, detail="Case already assigned to another reviewer. Unassign first.")

        case.assigned_reviewer = reviewer.email
        case.assigned_reviewer_id = reviewer.id
        case.status = "ASSIGNED"
        case.updated_at = datetime.utcnow()
        db.commit()
        log_event(db, case.case_id, "REVIEW_ASSIGNED", f"Reviewer Assigned ({reviewer.email})", "ADMIN", actor_id="admin", source_table="cases", source_record_id=str(case.id))
        return {"status": "assigned", "case_id": case_id, "reviewer_id": reviewer.id}