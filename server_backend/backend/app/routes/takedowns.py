import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.external_origin import ExternalOriginEvent
from app.models.takedown import TakedownRequest
from app.models.timeline import MediaTimelineEvent

from app.takedown.bundle import build_evidence_bundle

router = APIRouter()

@router.post("/{case_id}/prepare")
def prepare_takedowns(case_id: str, db: Session = Depends(get_db)):
    """
    Identifies all platforms an asset has circulated on and generates 'DRAFTED'/'READY_FOR_SUBMISSION' 
    bundles per platform. Strictly blocks if victim consent is not present.
    """
    case = db.query(Case).filter_by(case_id=case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
        
    # STRICT LEGAL GATE
    if not case.victim_confirmed_at or case.status not in ["CONFIRMED", "COMPLAINT_GENERATED"]:
        raise HTTPException(
            status_code=403, 
            detail="Takedowns cannot be generated without explicit victim consent confirmation and case status CONFIRMED or COMPLAINT_GENERATED."
        )
        
    analysis = db.query(AIAnalysis).filter_by(case_id=case_id).first()
    if not analysis:
        raise HTTPException(status_code=400, detail="Case lacks AI analysis")
        
    external_events = db.query(ExternalOriginEvent).filter_by(media_hash_sha256=analysis.sha256).all()
    if not external_events:
        raise HTTPException(status_code=400, detail="No external origin events detected for this case. Nothing to takedown.")
        
    # Extract unique platforms
    platforms = list(set([ev.platform for ev in external_events]))
    
    created_requests = []
    
    for platform in platforms:
        # Retry Safety / Idempotency Check
        existing = db.query(TakedownRequest).filter_by(case_id=case_id, platform=platform).first()
        if existing:
            continue
            
        takedown = TakedownRequest(
            case_id=case_id,
            platform=platform,
            status="READY_FOR_SUBMISSION"
        )
        db.add(takedown)
        created_requests.append(platform)
        
        # Timeline
        tl = MediaTimelineEvent(
            case_id=case_id,
            event_type="TAKEDOWN_PREPARED",
            actor_role="SYSTEM",
            event_label=f"Generated {platform} evidentiary complaint payload."
        )
        db.add(tl)
        
    if created_requests:
        # Build the physical zip bundle
        try:
            build_evidence_bundle(case_id, db, created_requests)
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Failed to generate bundle: {str(e)}")
            
        db.commit()
    
    return {"message": f"Prepared takedowns for {len(created_requests)} platforms", "platforms": created_requests}

@router.get("/{case_id}/bundle", response_class=FileResponse)
def get_takedown_bundle(case_id: str):
    """
    Serves the ZIP bundle locally for a Reviewer/Admin to download overriding cross-platform POST abstractions.
    """
    target = f"evidence/{case_id}/takedown_bundle.zip"
    if not os.path.exists(target):
        raise HTTPException(status_code=404, detail="Evidence bundle not found. Run prepare first.")
    return FileResponse(target, filename=f"{case_id}_takedown_evidence.zip")

@router.post("/{request_id}/submit")
def mark_takedown_submitted(request_id: int, admin_id: int = 1, reference_id: str = None, db: Session = Depends(get_db)):
    """
    The Human-in-the-Loop interface marks the specific takedown target as submitted.
    """
    takedown = db.query(TakedownRequest).filter_by(id=request_id).first()
    if not takedown:
        raise HTTPException(status_code=404, detail="Takedown request not found")
        
    if takedown.status not in ["DRAFTED", "READY_FOR_SUBMISSION"]:
        raise HTTPException(status_code=400, detail=f"Cannot submit. Request is already in {takedown.status} state.")
        
    takedown.status = "SUBMITTED"
    takedown.submitted_by = admin_id
    takedown.submitted_at = func.now()
    if reference_id:
        takedown.platform_reference_id = reference_id
        
    # Timeline
    tl = MediaTimelineEvent(
        case_id=takedown.case_id,
        event_type="TAKEDOWN_SUBMITTED",
        actor_role="ADMIN" if admin_id == 1 else "REVIEWER",
        event_label=f"Human reviewer explicitly submitted taking-down request to {takedown.platform}. Reference: {reference_id or 'N/A'}"
    )
    db.add(tl)
    db.commit()
    
    return {"message": "Takedown marked as submitted successfully.", "status": "SUBMITTED"}
