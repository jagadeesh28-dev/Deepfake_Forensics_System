import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import os
import shutil
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.timeline import MediaTimelineEvent
from app.models_legacy import Review, AuditLog
from app.intelligence.timeline_logger import log_event

# Emulate pipeline sequentially for tests
from app.ai.ai_worker import run_ai_pipeline
from app.routes.admin import assign_case, AssignPayload
from app.routes.reviewer import make_decision, DecisionRequest, close_case

def run_tests():
    print("\n" + "="*50)
    print(" VERIFY: TIMELINE INTELLIGENCE ")
    print("="*50)
    
    db = SessionLocal()
    
    case_id = "TEST_TIMELINE_001"
    email = "victim@test.com"
    filename = "timeline_test_media.jpg"
    uploads_dir = "uploads"
    
    os.makedirs(uploads_dir, exist_ok=True)
    try:
        shutil.copy("app/ai/sample_face.jpg", os.path.join(uploads_dir, filename))
    except FileNotFoundError:
        from PIL import Image
        img = Image.new('RGB', (100, 100), color='black')
        img.save(os.path.join(uploads_dir, filename))
        
    # Cleanup pre-existing test data
    db.query(MediaTimelineEvent).filter_by(case_id=case_id).delete()
    db.query(AIAnalysis).filter_by(case_id=case_id).delete()
    db.query(Review).filter_by(case_id=case_id).delete()
    db.query(AuditLog).filter_by(case_id=case_id).delete()
    db.query(Case).filter_by(case_id=case_id).delete()
    db.commit()
    
    print("\n[STEP 1] Simulating Upload...")
    case = Case(case_id=case_id, email=email, filename=filename, status="SUBMITTED")
    db.add(case)
    db.commit()
    
    ai_record = AIAnalysis(case_id=case_id, processing_status="PENDING")
    db.add(ai_record)
    db.commit()
    
    log_event(db, case_id, "UPLOAD", "Media uploaded by victim", "VICTIM", actor_id=email, source_table="cases", source_record_id=str(case.id))
    
    print("[STEP 2] Simulating AI Pipeline & Origin Tracking...")
    # This will trigger AI_ANALYSIS_COMPLETED and ORIGIN_DETECTED internal hooks via ai_worker.py
    run_ai_pipeline(case_id, os.path.join(uploads_dir, filename), "image")
    
    print("[STEP 3] Simulating Assign Reviewer...")
    # Direct mock of ASSIGN log:
    case.status = "ASSIGNED"
    case.assigned_reviewer = "reviewer@test.com"
    case.assigned_reviewer_id = 1
    db.commit()
    log_event(db, case_id, "REVIEW_ASSIGNED", "Reviewer Assigned (reviewer@test.com)", "ADMIN", actor_id="admin", source_table="cases", source_record_id=str(case.id))

    print("[STEP 4] Simulating Decision...")
    case.status = "AWAITING_VICTIM_CONFIRMATION"
    case.reviewer_decision = "CONFIRMED"
    case.victim_confirmation_token = "mock_token"
    db.commit()
    log_event(db, case_id, "REVIEW_DECISION_SUBMITTED", "Reviewer Decision: CONFIRMED", "REVIEWER", actor_id="reviewer@test.com")
    log_event(db, case_id, "VICTIM_CONSENT_SENT", "Victim Consent Email Sent", "SYSTEM")

    print("[STEP 5] Simulating Consent & PDF...")
    case.status = "COMPLAINT_GENERATED"
    db.commit()
    log_event(db, case_id, "VICTIM_CONSENT_CONFIRMED", "Victim Consent Confirmed", "VICTIM", actor_id=email)
    log_event(db, case_id, "COMPLAINT_GENERATED", "Legal Complaint Generated", "SYSTEM")

    print("[STEP 6] Simulating Case Closure & Deletion...")
    case.status = "CLOSED"
    db.commit()
    log_event(db, case_id, "CASE_CLOSED", "Case Closed: Test", "REVIEWER", actor_id="reviewer@test.com")
    log_event(db, case_id, "MEDIA_DELETED", "Physical Media Deleted", "SYSTEM")
    
    # -----------------------------
    # ASSERTIONS (HAPPY PATH)
    # -----------------------------
    print("\n[VALIDATION] Requesting full timeline...")
    from app.intelligence.timeline_builder import get_case_timeline
    timeline = get_case_timeline(db, case_id)
    
    expected_types = [
        "UPLOAD", "AI_ANALYSIS_COMPLETED", "ORIGIN_DETECTED",
        "REVIEW_ASSIGNED", "REVIEW_DECISION_SUBMITTED", "VICTIM_CONSENT_SENT",
        "VICTIM_CONSENT_CONFIRMED", "COMPLAINT_GENERATED", "CASE_CLOSED", "MEDIA_DELETED"
    ]
    
    found_types = [t['event_type'] for t in timeline]
    print(f"Timeline Length: {len(found_types)} events")
    
    for req in expected_types:
        assert req in found_types, f"Missing event type: {req}"
        print(f"PASS: Found {req}")
        
    print("\n[VALIDATION] Testing Court-Grade Immutability...")
    # Case is CLOSED. Try to log a normal event.
    log_event(db, case_id, "REVIEW_ASSIGNED", "This should fail", "ADMIN")
    
    immutability_check = get_case_timeline(db, case_id)
    assert len(immutability_check) == len(timeline), "Timeline Immutability Violated! Let closed cases append active states!"
    print("PASS: Immutability Engine properly blocked state manipulation on CLOSED case.")
    
    db.close()
    print("\n=== All Timeline Validation Tests Passed ===")

if __name__ == "__main__":
    run_tests()
