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

BASE_URL = "http://localhost:8000/api"
ADMIN_EMAIL = "admin@example.com"
TARGET_EMAIL = "media_test_reviewer@example.com"
DB_PATH = "d:/projects/projects/server_backend/backend/deepfake_shield.db"

def run():
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print("--- FIXING USER IN DB ---", flush=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    
    # Get Admin Hash
    cur.execute("SELECT password_hash FROM users WHERE email=?", (ADMIN_EMAIL,))
    row = cur.fetchone()
    if not row:
        print("Admin not found")
        return
    admin_hash = row[0]
    
    # Update Target
    cur.execute("UPDATE users SET password_hash=?, is_active=1 WHERE email=?", (admin_hash, TARGET_EMAIL))
    conn.commit()
    conn.close()
    
    print("--- LOGGING IN ---")
    resp = requests.post(f"{BASE_URL}/auth/login/reviewer", json={"email": TARGET_EMAIL, "password": "TestAdmin123"})
    if resp.status_code != 200:
        print(f"Login failed: {resp.text}")
        return
    token = resp.json()["access_token"]
    
    print("--- FETCHING MEDIA ---")
    # Need case ID. We'll search for one assigned to this user from previous runs?
    # Or just list cases.
    resp = requests.get(f"{BASE_URL}/reviewer/cases", headers={"Authorization": f"Bearer {token}"})
    cases = resp.json()
    if not cases:
        print("No cases assigned to this user. Assign one via Admin API manually or relying on previous state.")
        # We need a case.
        # Let's create one quickly via DB?
        # Re-using DB hack to create case.
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        
        import secrets, datetime
        case_id = secrets.token_urlsafe(16)
        # Check user id
        cur.execute("SELECT id FROM users WHERE email=?", (TARGET_EMAIL,))
        uid = cur.fetchone()[0]
        
        # Ensure dummy file
        if not os.path.exists("uploads/victim_example_com_header_test.jpg"):
             with open("uploads/victim_example_com_header_test.jpg", "wb") as f:
                 f.write(b"header test content")
        
        cur.execute("INSERT INTO cases (case_id, email, filename, status, created_at, assigned_reviewer, assigned_reviewer_id) VALUES (?, ?, ?, ?, ?, ?, ?)", 
                    (case_id, "victim@example.com", "victim_example_com_header_test.jpg", "Submitted", datetime.datetime.utcnow(), TARGET_EMAIL, uid))
        conn.commit()
        conn.close()
        print(f"Created case {case_id}")
    else:
        case_id = cases[0]["case_id"]
        print(f"Using case {case_id}")

    # Fetch using Curl to avoid python stream issues
    print(f"\n=== CURL OUTPUT ===")
    import subprocess
    cmd = f'curl -v -H "Authorization: Bearer {token}" "{BASE_URL}/reviewer/cases/{case_id}/media"'
    subprocess.run(cmd, shell=True)

if __name__ == "__main__":
    run()
