import os
import shutil
import secrets
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.case import Case
from app.models.otp import OTP
from app.models.ai_analysis import AIAnalysis
from app.ai.ai_worker import run_ai_pipeline
from app.intelligence.timeline_logger import log_event

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
def upload_file(
    background_tasks: BackgroundTasks,
    email: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # ✅ Verify OTP
    otp = db.query(OTP).filter(
        OTP.email == email,
        OTP.verified == True
    ).first()

    if not otp:
        raise HTTPException(status_code=403, detail="OTP not verified")

    # ✅ Validate File Type (Security)
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.mp4', '.mkv', '.webm'}
    ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png', 'video/mp4', 'video/webm', 'video/x-matroska'}

    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Unsupported file extension")
    
    if file.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported MIME type")

    # ✅ Save file
    filename = f"{email}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # ✅ Create case with unpredictable case_id
    case_id_str = secrets.token_urlsafe(16)
    case = Case(
        case_id=case_id_str,
        email=email,
        filename=filename,
        status="SUBMITTED"
    )

    db.add(case)
    db.commit()

    # Pre-create AIAnalysis placeholder in PENDING state
    ai_record = AIAnalysis(
        case_id=case_id_str,
        processing_status="PENDING"
    )
    db.add(ai_record)
    db.commit()

    log_event(
        db=db,
        case_id=case.case_id,
        event_type="UPLOAD",
        event_label="Media uploaded by victim",
        actor_role="VICTIM",
        actor_id=email,
        source_table="cases",
        source_record_id=str(case.id)
    )

    # Trigger AI forensics pipeline
    media_type = "image" if ext in {'.jpg', '.jpeg', '.png'} else "video"
    background_tasks.add_task(run_ai_pipeline, case.case_id, file_path, media_type)

    return {
        "success": True,
        "case_id": case.case_id,
        "id": case.id,
        "message": "File uploaded successfully"
    }