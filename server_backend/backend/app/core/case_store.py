# In-memory case storage (mock database)
from datetime import datetime

cases = []

def add_case(case_id, ai_result):
    cases.append({
        "id": case_id,
        "ai_result": ai_result,
        "status": "UNDER_REVIEW",
        "reviewer": None,
        "decision": None,
        "locked": False,
        "timestamp": datetime.now()
    })

def get_case(case_id):
    for c in cases:
        if c["id"] == case_id:
            return c
    return None