from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Case
from app.models_legacy import AuditLog
from app.intelligence.timeline_logger import log_event
from datetime import datetime

router = APIRouter()

@router.get("/confirm")
def confirm_case(token: str = Query(..., description="Secure confirmation token"), db: Session = Depends(get_db)):
    """
    Victim confirms the case via email link.
    Token must match and case must be in AWAITING_VICTIM_CONFIRMATION state.
    """
    case = db.query(Case).filter(Case.victim_confirmation_token == token).first()

    if not case:
        raise HTTPException(status_code=400, detail="Invalid confirmation token")

    if case.status != "AWAITING_VICTIM_CONFIRMATION":
        if case.status in ["CONFIRMED", "COMPLAINT_GENERATED", "CLOSED"]:
            raise HTTPException(status_code=400, detail="Token already consumed. Case cannot be re-confirmed.")
        raise HTTPException(status_code=400, detail="Case is not awaiting confirmation")

    # Confirm Case
    case.status = "CONFIRMED"
    case.victim_confirmed_at = datetime.utcnow()
    # Invalidate token to prevent reuse (optional, but good practice, though status check covers it)
    # case.victim_confirmation_token = None 

    # Log Confirmation
    audit_log = AuditLog(
        case_id=case.case_id,
        action="VICTIM_CONFIRMED",
        performed_by=case.email, # Victim themselves
        details="Consent granted via email token"
    )
    db.add(audit_log)
    
    log_event(db, case.case_id, "VICTIM_CONSENT_CONFIRMED", "Victim Consent Confirmed", "VICTIM", actor_id=case.email, source_table="cases", source_record_id=str(case.id))
    
    # GENERATE COMPLAINT STUB
    # In a real system, this would generate a PDF or notify legal.
    # We log it.
    from app.agents.complaint import TelegramTakedownAgent
    agent = TelegramTakedownAgent()
    try:
        report_path = agent.generate_report(case, []) # Pass audit logs if available
        case.complaint_file_path = report_path
        
        audit_log_complaint = AuditLog(
            case_id=case.case_id,
            action="COMPLAINT_GENERATED",
            performed_by="SYSTEM",
            details=f"Formal complaint generated following victim consent: {report_path}"
        )
        db.add(audit_log_complaint)
        
        log_event(db, case.case_id, "COMPLAINT_GENERATED", "Legal Complaint Generated", "SYSTEM", source_table="cases", source_record_id=str(case.id))
        
        # Advance State
        # case.status = "COMPLAINT_GENERATED" # Or stick to CONFIRMED? 
        # Requirement says: Complaint generated ONLY after victim consent.
        # Step 7 says: After complaint generation: status -> COMPLAINT_GENERATED
        case.status = "COMPLAINT_GENERATED"

    except Exception as e:
        print(f"Failed to generate complaint: {e}")
        # Log error but don't fail the confirmation request?
        # Or fail it? Strict requirements say "Complaint is generated ONLY after victim consent"
        # If generation fails, we should probably fail the request or retry.
        # For now, log.
        audit_log = AuditLog(
            case_id=case.case_id,
            action="COMPLAINT_GENERATION_FAILED",
            performed_by="SYSTEM",
            details=str(e)
        )
        db.add(audit_log)
        raise HTTPException(status_code=500, detail="Failed to generate complaint report")

    db.commit()

    return {"message": "Case confirmed successfully. A formal complaint has been generated."}
