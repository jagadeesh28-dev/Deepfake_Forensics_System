import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import requests
import sqlite3
import os
import secrets
import datetime
import time

BASE_URL = "http://localhost:8000/api"
DB_PATH = "d:/projects/projects/server_backend/backend/deepfake_shield.db"

# Credentials
REVIEWER_EMAIL = "victim_test_reviewer@example.com"
REVIEWER_PASS = "TestAdmin123"
VICTIM_EMAIL = "consenting_victim@example.com"

def run():
    print("🚀 STARTED: Victim Consent Workflow Verification")
    
    # 1. Setup Data (Reviewer & Case)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Ensure Reviewer Exists
    cur.execute("SELECT id, password_hash FROM users WHERE email='admin@example.com'")
    admin_row = cur.fetchone()
    if not admin_row:
        print("❌ Admin not found. Run setup first.")
        return
    admin_hash = admin_row[1]

    cur.execute("SELECT id FROM users WHERE email=?", (REVIEWER_EMAIL,))
    row = cur.fetchone()
    if not row:
        cur.execute("INSERT INTO users (email, password_hash, role, is_active, created_at) VALUES (?, ?, ?, 1, ?)",
                    (REVIEWER_EMAIL, admin_hash, "reviewer", datetime.datetime.utcnow()))
        reviewer_id = cur.lastrowid
    else:
        reviewer_id = row[0]
        cur.execute("UPDATE users SET password_hash=?, is_active=1 WHERE id=?", (admin_hash, reviewer_id))
    
    # Create Case
    case_id = secrets.token_urlsafe(10)
    cur.execute("INSERT INTO cases (case_id, email, filename, status, created_at, assigned_reviewer, assigned_reviewer_id) VALUES (?, ?, 'dummy.jpg', 'UNDER_REVIEW', ?, ?, ?)",
                (case_id, VICTIM_EMAIL, datetime.datetime.utcnow(), REVIEWER_EMAIL, reviewer_id))
    
    conn.commit()
    conn.close()
    print(f"✅ Setup Complete: Case {case_id} assigned to {REVIEWER_EMAIL}")

    # 2. Login Reviewer
    resp = requests.post(f"{BASE_URL}/auth/login/reviewer", json={"email": REVIEWER_EMAIL, "password": REVIEWER_PASS})
    if resp.status_code != 200:
        print(f"❌ Login Failed: {resp.text}")
        return
    token = resp.json()["access_token"]
    print("✅ Reviewer Logged In")

    # 3. Submit Decision
    print(f"👉 Submitting Decision for Case {case_id}...")
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"case_id": case_id, "decision": "VIOLATION", "remarks": "Deepfake confirmed."}
    
    resp = requests.post(f"{BASE_URL}/reviewer/decision", json=payload, headers=headers)
    if resp.status_code != 200:
        print(f"❌ Decision Failed: {resp.text}")
        return
    print(f"✅ Decision Submitted: {resp.json()}")

    # 4. Verify DB State (Status & Token)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT status, victim_confirmation_token FROM cases WHERE case_id=?", (case_id,))
    row = cur.fetchone()
    status, confirm_token = row
    conn.close()

    if status != "AWAITING_VICTIM_CONFIRMATION":
        print(f"❌ Wrong Status: {status}")
        return
    if not confirm_token:
        print("❌ No Confirmation Token Generated")
        return
    print(f"✅ Case Status: {status}")
    print(f"✅ Token Generated: {confirm_token}")

    # 5. Victim Confirmation
    print("👉 Simulating Victim Confirmation Click...")
    confirm_url = f"{BASE_URL}/victim/confirm?token={confirm_token}"
    resp = requests.get(confirm_url)
    
    if resp.status_code != 200:
        print(f"❌ Confirmation Failed: {resp.text}")
        return
    print(f"✅ Confirmation Success: {resp.json()}")

    # 6. Final Verify
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT status, victim_confirmed_at FROM cases WHERE case_id=?", (case_id,))
    row = cur.fetchone()
    final_status, confirmed_at = row
    conn.close()

    if final_status != "CONFIRMED":
        print(f"❌ Final Status Mismatch: {final_status}")
        return
    if not confirmed_at:
        print("❌ Confirmed At Timestamp Missing")
        return
    
    print("🎉 SUCCESS: Full Victim Consent Workflow Verified!")

if __name__ == "__main__":
    run()
