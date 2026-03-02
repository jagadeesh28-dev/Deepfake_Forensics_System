from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
import mimetypes
import os
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db import get_db
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.origin import MediaOriginIntelligence
from app.models_legacy import Review, AuditLog, User
from app.utils.jwt import require_reviewer, get_current_user
from app.intelligence.timeline_logger import log_event
from app.intelligence.timeline_builder import get_case_timeline
from passlib.context import CryptContext
from datetime import datetime

router = APIRouter()
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

class DecisionRequest(BaseModel):
    case_id: str
    decision: str
    remarks: str = ""

class ResetPasswordRequest(BaseModel):
    new_password: str

class ContentOverrideRequest(BaseModel):
    content_type: str
    reason: str

@router.post("/activate")
def activate_reviewer(token: str, db: Session = Depends(get_db)):
    """Activate reviewer account using activation token"""
    user = db.query(User).filter(
        User.activation_token == token,
        User.token_expires_at > datetime.utcnow(),
        User.is_active == False
    ).first()

    if not user:
        raise HTTPException(status_code=400, detail="Invalid or expired activation token")

    user.is_active = True
    user.activation_token = None
    user.token_expires_at = None
    db.commit()

    return {"message": "Account activated successfully. Please login with your temporary password and reset it."}

@router.post("/reset-password")
def reset_password(data: ResetPasswordRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Reset password for reviewer (required after activation)"""
    if not current_user.must_reset_password:
        raise HTTPException(status_code=400, detail="Password reset not required")

    if len(data.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    current_user.password_hash = pwd_context.hash(data.new_password)
    current_user.must_reset_password = False
    db.commit()

    return {"message": "Password reset successfully"}

@router.get("/cases")
def get_reviewer_cases(current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    cases = db.query(Case).outerjoin(AIAnalysis, Case.case_id == AIAnalysis.case_id)\
        .filter(Case.assigned_reviewer == current_user.email)\
        .order_by(AIAnalysis.effective_priority.desc().nulls_last()).all()
        
    return [
        {
            "case_id": case.case_id,
            "status": case.status,
            "assigned_reviewer": case.assigned_reviewer,
            "created_at": case.created_at.isoformat() if case.created_at else None,
            "priority_score": case.ai_analysis.effective_priority if case.ai_analysis else 30,
            "risk_level": case.ai_analysis.risk_level if case.ai_analysis else "LOW",
            "content_type": case.ai_analysis.content_type if case.ai_analysis else "NON_SEXUAL"
        }
        for case in cases
    ]
@router.get("/cases/{case_id}")
def get_case_details(case_id: str, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    """
    Get details of a specific case by case_id string.
    """
    case = db.query(Case).filter(Case.case_id == case_id).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    # Strict ownership check
    # Strict ownership check
    if case.assigned_reviewer_id != current_user.id:
        # Log unauthorized attempt
        db.add(AuditLog(
            case_id=case.case_id,
            action="ACCESS_DENIED_VIEW",
            performed_by=current_user.email,
            details=f"Attempted to view case {case.case_id} not assigned to them."
        ))
        db.commit()
        raise HTTPException(status_code=403, detail="Access denied: Case not assigned to you")

    ai = getattr(case, 'ai_analysis', None)
    ai_result = None
    origin_intel = None
    
    if ai:
        ai_result = {
            "status": ai.processing_status,
            "deepfake_probability": ai.deepfake_probability,
            "tamper_score": ai.tamper_score,
            "confidence": ai.confidence,
            "inference_mode": ai.inference_mode,
            "phash_distance": ai.phash_distance_from_known,
            "content_type": ai.content_type,
            "sexual_probability": ai.sexual_probability,
            "risk_level": ai.risk_level,
            "priority_score": ai.effective_priority,
            "reviewer_override_content_type": ai.reviewer_override_content_type,
            "reviewer_override_reason": ai.reviewer_override_reason
        }
        
        # Advisory Origin Extraction
        if ai.sha256:
            origin_record = db.query(MediaOriginIntelligence).filter(MediaOriginIntelligence.media_hash_sha256 == ai.sha256).first()
            if origin_record:
                # Mask identities! Determine if 'near_duplicate' flag should be passed without revealing exact mapping case ids.
                near_duplicate = False
                similarity_confidence = None
                
                # Check near-duplicates:
                if origin_record.phash_similarity_scores:
                    near_duplicate = True
                    min_dist = min(origin_record.phash_similarity_scores.values())
                    if min_dist <= 2:
                        similarity_confidence = "HIGH"
                    elif min_dist <= 5:
                        similarity_confidence = "MEDIUM"
                    else:
                        similarity_confidence = "LOW"
                
                origin_intel = {
                    "first_seen_at": origin_record.first_seen_at.isoformat(),
                    "reuse_count": origin_record.reuse_count,
                    "is_near_duplicate": near_duplicate,
                    "similarity_confidence": similarity_confidence
                }

    timeline = get_case_timeline(db, case.case_id)

    return {
        "id": case.id,
        "case_id": case.case_id,
        "status": case.status,
        "victim_email": case.email, 
        "created_at": case.created_at.isoformat() if case.created_at else None,
        "assigned_reviewer": case.assigned_reviewer,
        "has_media": bool(case.filename), 
        "media_type": None, 
        "ai_result": ai_result,
        "origin_intelligence": origin_intel,
        "timeline": timeline
    }


@router.get("/cases/{case_id}/media")
def get_case_media(case_id: str, request: Request, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    """
    Securely stream the media file for a case by case_id string.
    """
    case = db.query(Case).filter(Case.case_id == case_id).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.assigned_reviewer_id != current_user.id:
        # Log unauthorized attempt
        db.add(AuditLog(
            case_id=case.case_id,
            action="ACCESS_DENIED_MEDIA",
            performed_by=current_user.email,
            details=f"Attempted to stream media for case {case.case_id}."
        ))
        db.commit()
        raise HTTPException(status_code=403, detail="Access denied: Case not assigned to you")

    if not case.filename:
        raise HTTPException(status_code=404, detail="No media file associated with this case")

    # Construct secure path
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    uploads_dir = os.path.join(base_dir, "uploads")
    file_path = os.path.join(uploads_dir, case.filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Media file not found on server")

    # Create audit log for media access
    audit_log = AuditLog(
        case_id=case.case_id,
        action="MEDIA_ACCESSED",
        performed_by=current_user.email,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    db.add(audit_log)
    db.commit()

    # Detect MIME type
    mimetypes.init()
    mime_type, _ = mimetypes.guess_type(file_path)
    
    if not mime_type:
        # Fallback based on extension
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ['.jpg', '.jpeg']:
            mime_type = 'image/jpeg'
        elif ext == '.png':
            mime_type = 'image/png'
        elif ext == '.mp4':
            mime_type = 'video/mp4'
        elif ext == '.webm':
            mime_type = 'video/webm'
        else:
            mime_type = "application/octet-stream"

    headers = {
        "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
        "Pragma": "no-cache",
        "X-Content-Type-Options": "nosniff",
        "Content-Disposition": "inline",
        "Accept-Ranges": "bytes"
    }

    return StreamingResponse(
        open(file_path, "rb"),
        media_type=mime_type,
        headers=headers
    )

@router.post("/cases/{case_id}/override-content")
def override_content_type(case_id: str, data: ContentOverrideRequest, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case or case.assigned_reviewer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
        
    ai = case.ai_analysis
    if not ai:
        raise HTTPException(status_code=400, detail="AI Analysis not complete")

    ai.reviewer_override_content_type = data.content_type
    ai.reviewer_override_reason = data.reason
    
    # Recalculate priority
    deepfake_prob = ai.deepfake_probability if ai.deepfake_probability is not None else (ai.tamper_score or 0)
    
    if data.content_type == "SEXUAL" and deepfake_prob >= 0.7:
        ai.risk_level = "CRITICAL"
        ai.priority_score = 100
    elif data.content_type == "SEXUAL":
        ai.risk_level = "HIGH"
        ai.priority_score = 80
    elif deepfake_prob >= 0.7:
        ai.risk_level = "MEDIUM"
        ai.priority_score = 60
    else:
        ai.risk_level = "LOW"
        ai.priority_score = 30
        
    db.commit()
    
    log_event(db, case_id, "REVIEWER_OVERRIDE_APPLIED", f"Content Type Overridden -> {data.content_type} ({data.reason})", "REVIEWER", actor_id=current_user.email, source_table="ai_analysis", source_record_id=str(ai.id))
    log_event(db, case_id, "RISK_CLASSIFIED", f"Risk Level Reassigned: {ai.risk_level}", "SYSTEM", source_table="ai_analysis", source_record_id=str(ai.id))
    
    return {"status": "success", "risk_level": ai.risk_level, "priority_score": ai.effective_priority}

@router.post("/decision")
def make_decision(data: DecisionRequest, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    case = db.query(Case).filter(
        Case.case_id == data.case_id
    ).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    try:
        # Strict: Ensure assigned to this reviewer
        if str(case.assigned_reviewer_id) != str(current_user.id):
            raise HTTPException(status_code=400, detail="Case not assigned to you")

        # Strict: Check state
        if case.status in ["CLOSED", "AWAITING_VICTIM_CONFIRMATION", "CONFIRMED", "REJECTED"]:
            raise HTTPException(status_code=400, detail=f"Cannot change decision for case in status {case.status}")

        # Process Decision
        import secrets
        token = secrets.token_urlsafe(32)
        
        # Create review record (Initial)
        review = Review(
            case_id=data.case_id,
            reviewer_name=current_user.email,
            decision=data.decision,
            remarks=data.remarks
        )
        db.add(review)

        # Check for Acceleration Rules
        is_critical = False
        if getattr(case, 'ai_analysis', None) and case.ai_analysis.risk_level == "CRITICAL":
            is_critical = True
            log_event(db, case.case_id, "ACCELERATION_TRIGGERED", "CRITICAL Abuse Protocol Activated - SLA shortened, auto-generating draft complaint.", "SYSTEM", source_table="cases", source_record_id=str(case.id))

        # EXPLICIT UPDATE to avoid triggering 'prevent_reassignment'
        db.query(Case).filter(Case.case_id == data.case_id).update({
            "reviewer_decision": data.decision,
            "status": "AWAITING_VICTIM_CONFIRMATION",
            "victim_confirmation_token": token
        })
        
        # Reload case to get refreshed data for email if needed (though we have what we need)
        db.expire(case) 
        case = db.query(Case).filter(Case.case_id == data.case_id).first()

        # Create audit log
        audit_log = AuditLog(
            case_id=data.case_id,
            action=f"DECISION_SUBMITTED: {data.decision}",
            performed_by=current_user.email,
            details=f"Status -> AWAITING_VICTIM_CONFIRMATION"
        )
        db.add(audit_log)
        
        # FLUSH pending changes but DO NOT COMMIT until email sends
        db.flush()

        # Send Email to Victim
        from app.utils.email import send_email
        confirm_link = f"http://localhost:3000/victim/confirm?token={token}"
        
        try:
            send_email(
                to_email=case.email,
                subject=f"Action Required: Case {case.case_id} Review Complete{' [CRITICAL URGENCY]' if is_critical else ''}",
                body=f"""
                Hello,

                The review for your case ({case.case_id}) has been completed.

                Reviewer Decision: {data.decision}
                Remarks: {data.remarks}

                To proceed with generating a formal complaint/report, you MUST confirm this action.
                
                Please click the link below to confirm:
                {confirm_link}
                
                This link is valid for 24 hours.

                — Morph-Guard Cyber Forensics
                """
            )
            # Email success -> Commit Transaction
            db.commit()
            log_event(db, case.case_id, "REVIEW_DECISION_SUBMITTED", f"Reviewer Decision: {data.decision}", "REVIEWER", actor_id=current_user.email, source_table="reviews", source_record_id=str(review.id))
            log_event(db, case.case_id, "VICTIM_CONSENT_SENT", "Victim Consent Email Sent", "SYSTEM", source_table="cases", source_record_id=str(case.id))
            
            # Acceleration Rule: Pre-generate draft if CRITICAL
            if is_critical and data.decision == "CONFIRMED":
                from app.agents.complaint import TelegramTakedownAgent
                try:
                    agent = TelegramTakedownAgent()
                    agent.generate_report(case, None)
                    print(f"[Acceleration] Pre-generated complaint draft for CRITICAL case {case.case_id}")
                except Exception as e:
                    print(f"[Acceleration] Failed to pre-generate draft for {case.case_id}: {e}")
            
        except Exception as e:
            # Email failed -> ROLLBACK DB
            db.rollback()
            import traceback
            traceback.print_exc()
            print(f"Failed to send victim confirmation email: {e}")
            raise HTTPException(status_code=500, detail="Failed to send confirmation email. Decision rolled back.")

        return {"message": "Decision recorded. Victim confirmation email sent."}
    except HTTPException as he:
        # Re-raise HTTP exceptions so they propagate as 4xx/5xx correctly
        raise he
    except Exception as e:
        db.rollback() # Ensure rollback on any other error
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

class LogRequest(BaseModel):
    case_id: str
    action: str

@router.post("/log")
def log_action(data: LogRequest, request: Request, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    """Log client-side security events"""
    audit_log = AuditLog(
        case_id=data.case_id,
        action=data.action,
        performed_by=current_user.email,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent")
    )
    db.add(audit_log)
    db.commit()
    return {"status": "logged"}


@router.get("/cases/{case_id}/complaint")
def get_complaint(case_id: str, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    """
    Securely download the generated complaint PDF.
    """
    case = db.query(Case).filter(Case.case_id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.assigned_reviewer_id != current_user.id:
        # Log unauthorized attempt
        db.add(AuditLog(
            case_id=case.case_id,
            action="ACCESS_DENIED_COMPLAINT",
            performed_by=current_user.email,
            details=f"Attempted to download complaint for case {case.case_id}."
        ))
        db.commit()
        raise HTTPException(status_code=403, detail="Access denied")

    if not case.complaint_file_path or not os.path.exists(case.complaint_file_path):
        raise HTTPException(status_code=404, detail="Complaint not generated yet")

    return StreamingResponse(
        open(case.complaint_file_path, "rb"),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=COMPLAINT_{case.case_id}.pdf"}
    )


@router.post("/close-case")
def close_case(data: dict, current_user=Depends(require_reviewer), db: Session = Depends(get_db)):
    """Close a case and delete associated media file"""
    import os
    
    case_id = data.get("case_id")
    remarks = data.get("remarks", "Case closed")
    
    if not case_id:
        raise HTTPException(status_code=400, detail="case_id required")
    
    # Find case by integer ID
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.assigned_reviewer == current_user.email
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="Case not found or not assigned to this reviewer")
    
    if case.status == "CLOSED":
        raise HTTPException(status_code=400, detail="Case already closed")
    
    # Delete media file if it exists
    media_path = None
    if case.filename:
        uploads_dir = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
        media_path = os.path.join(uploads_dir, case.filename)
        
        if os.path.exists(media_path):
            try:
                os.remove(media_path)
                print(f"[Deleted media] {media_path}")
            except Exception as e:
                print(f"⚠️ Error deleting media: {e}")
                # Continue anyway - don't fail if deletion fails
    
    # Update case status
    case.status = "CLOSED"
    
    # Create review record if remarks provided
    if remarks:
        review = Review(
            case_id=case.case_id,
            reviewer_name=current_user.email,
            decision="Reviewed",
            remarks=remarks
        )
        db.add(review)
    
    # Create audit log
    audit_log = AuditLog(
        action="CASE_CLOSED",
        performed_by=current_user.email
    )
    db.add(audit_log)
    
    db.commit()
    
    log_event(db, case.case_id, "CASE_CLOSED", f"Case Closed: {remarks}", "REVIEWER", actor_id=current_user.email, source_table="cases", source_record_id=str(case.id))
    
    if case.filename and media_path and not os.path.exists(media_path):
        log_event(db, case.case_id, "MEDIA_DELETED", "Physical Media Deleted", "SYSTEM", source_table="cases", source_record_id=str(case.id))
    
    return {
        "status": "success",
        "message": "Case closed successfully",
        "case_id": case_id,
        "media_deleted": media_path is not None and os.path.exists(media_path) == False
    }