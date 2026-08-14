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
from app.models.case import Case
from app.models.ai_analysis import AIAnalysis
from app.models.timeline import MediaTimelineEvent
from app.models import User
from app.models_legacy import Review, AuditLog
from passlib.context import CryptContext

from app.ai.ai_worker import run_ai_pipeline
from app.ai.content_classifier import classify_content

def run_tests():
    print("\n" + "="*60)
    print(" VERIFY: HYBRID SEXUAL DEEPFAKE RISK ENGINE ")
    print("="*60)
    
    db = SessionLocal()
    
    # Pre-setup files
    uploads_dir = "uploads"
    os.makedirs(uploads_dir, exist_ok=True)
    
    # We will simulate 4 different cases to hit different risk paths.
    
    cases = [
        {"id": "TEST_RISK_001", "name": "Normal Photo", "file": "normal.jpg", "expected_risk": "LOW"},
        {"id": "TEST_RISK_002", "name": "Explicit Deepfake", "file": "explicit_deepfake.jpg", "expected_risk": "CRITICAL"},
        {"id": "TEST_RISK_003", "name": "Explicit Real", "file": "explicit_real.jpg", "expected_risk": "HIGH"},
        {"id": "TEST_RISK_004", "name": "Corrupted File", "file": "corrupted.jpg", "expected_risk": "LOW"}  # handled gracefully
    ]
    
    # We will mock the classifier responses slightly differently for each file using our deterministic hash behavior, but since our mock uses strings, we just inject specific values directly in DB to test the downstream logic, or we let the mock run.
    # Actually, the deterministic mock relies on the file path string! Let's just create AIAnalysis manually to test logic, or mock the `analyze_image` and `classify_content` functions via patching.
    # Since this is a simple python script, patching the functions is very easy.
    import unittest.mock as mock
    
    # Clean DB
    db.query(MediaTimelineEvent).filter(MediaTimelineEvent.case_id.like("TEST_RISK_%")).delete(synchronize_session=False)
    db.query(AIAnalysis).filter(AIAnalysis.case_id.like("TEST_RISK_%")).delete(synchronize_session=False)
    db.query(Review).filter(Review.case_id.like("TEST_RISK_%")).delete(synchronize_session=False)
    db.query(AuditLog).filter(AuditLog.case_id.like("TEST_RISK_%")).delete(synchronize_session=False)
    db.query(Case).filter(Case.case_id.like("TEST_RISK_%")).delete(synchronize_session=False)
    db.commit()

    # --- SETUP REVIEWER ---
    reviewer_email = "risk_reviewer@test.com"
    reviewer = db.query(User).filter_by(email=reviewer_email).first()
    if not reviewer:
        reviewer = User(email=reviewer_email, password_hash="dummy_hash", role="reviewer", is_active=True)
        db.add(reviewer)
        db.commit()

    for c in cases:
        # Create Case
        case = Case(case_id=c["id"], email="victim@test.com", filename=c["file"], assigned_reviewer=reviewer_email, assigned_reviewer_id=reviewer.id)
        db.add(case)
        db.commit()
        
        analysis = AIAnalysis(case_id=c["id"], processing_status="PENDING")
        db.add(analysis)
        db.commit()
        
        # We will directly run the pipeline block, but mock the classifiers
        import app.ai.ai_worker
        with mock.patch('app.ai.ai_worker.analyze_image') as mock_deepfake, \
             mock.patch('app.ai.ai_worker.classify_content') as mock_sexual:
            
            if "Normal" in c["name"]:
                mock_deepfake.return_value = {"deepfake_probability": 0.1, "face_count": 1}
                mock_sexual.return_value = {"sexual_probability": 0.1, "content_type": "NON_SEXUAL"}
            elif "Explicit Deepfake" in c["name"]:
                mock_deepfake.return_value = {"deepfake_probability": 0.9, "face_count": 1}
                mock_sexual.return_value = {"sexual_probability": 0.95, "content_type": "SEXUAL"}
            elif "Explicit Real" in c["name"]:
                mock_deepfake.return_value = {"deepfake_probability": 0.1, "face_count": 1}
                mock_sexual.return_value = {"sexual_probability": 0.85, "content_type": "SEXUAL"}
            elif "Corrupted" in c["name"]:
                mock_deepfake.side_effect = Exception("Corrupt file")
                mock_sexual.return_value = {"sexual_probability": 0.0, "content_type": "NON_SEXUAL"}
            
            if "Corrupted" not in c["name"]:
                open(os.path.join(uploads_dir, c["file"]), "w").close() # touch file
                
            run_ai_pipeline(c["id"], os.path.join(uploads_dir, c["file"]), "image")
            
        print(f"Ran AI Pipeline for: {c['name']}")

    # --- ASSERTIONS ---
    print("\n[VALIDATION] Checking Fusion Outcomes...")
    analyses = db.query(AIAnalysis).filter(AIAnalysis.case_id.like("TEST_RISK_%")).all()
    for a in analyses:
        print(f"Case {a.case_id} => Risk: {a.risk_level}, Priority: {a.priority_score}, Content: {a.content_type}, DF Prob: {a.deepfake_probability}, Sexual Prob: {a.sexual_probability}")
        
    for c in cases:
        a = db.query(AIAnalysis).filter_by(case_id=c["id"]).first()
        if "Corrupted" in c["name"]:
            assert a.processing_status == "FAILED", f"Expected FAILED, got {a.processing_status}"
            print(f"PASS: Corrupted file handled cleanly ({c['name']})")
        else:
            assert a.risk_level == c["expected_risk"], f"Expected {c['expected_risk']} for {c['name']}, got {a.risk_level}"
            print(f"PASS: Assigned correct risk {a.risk_level} to {c['name']}")
            
            # Verify Timeline hook
            event = db.query(MediaTimelineEvent).filter_by(case_id=c["id"], event_type="RISK_CLASSIFIED").first()
            assert event is not None, f"Missing RISK_CLASSIFIED timeline hook for {c['id']}"
            print(f"PASS: Recorded RISK_CLASSIFIED trace for {c['name']}")
    
    # --- TEST 5: REVIEWER OVERRIDE API LOGIC ---
    print("\n[VALIDATION] Testing Reviewer Override / Acceleration Rules...")
    from app.routes.reviewer import override_content_type, ContentOverrideRequest, make_decision, DecisionRequest
    
    # Let's override the "Normal Photo" to SEXUAL. It has DF = 0.1. So it should become HIGH.
    normal_case_id = "TEST_RISK_001"
    req = ContentOverrideRequest(content_type="SEXUAL", reason="Human confirmed explicit material")
    result = override_content_type(normal_case_id, req, current_user=reviewer, db=db)
    
    assert result["risk_level"] == "HIGH", f"Expected HIGH after override, got {result['risk_level']}"
    assert result["priority_score"] == 80, f"Expected Priority 80, got {result['priority_score']}"
    print("PASS: Human Reviewer successfully overrode AI Content Classifier, priority instantly recalculated.")
    
    override_event = db.query(MediaTimelineEvent).filter_by(case_id=normal_case_id, event_type="REVIEWER_OVERRIDE_APPLIED").first()
    assert override_event is not None
    print("PASS: Official timeline recorded the exact human override intervention in Court evidence log.")
    
    # Trigger Decision on CRITICAL case to test Acceleration Route
    critical_case_id = "TEST_RISK_002"
    dec_req = DecisionRequest(case_id=critical_case_id, decision="CONFIRMED", remarks="CRITICAL confirm.")
    
    try:
        make_decision(dec_req, current_user=reviewer, db=db)
    except Exception as e:
        print(f"Ignored minor make_decision mock fail (email mock): {e}")

    accel_event = db.query(MediaTimelineEvent).filter_by(case_id=critical_case_id, event_type="ACCELERATION_TRIGGERED").first()
    assert accel_event is not None, "Missing ACCELERATION_TRIGGERED timeline hook."
    print("PASS: Acceleration Protocol fired correctly for CRITICAL sexual deepfake case.")
    
    db.close()
    print("\n=== All Risk Engine Matrix Tests Passed ===")

if __name__ == "__main__":
    run_tests()
