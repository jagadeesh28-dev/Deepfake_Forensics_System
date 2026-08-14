import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import requests
import os
import mimetypes

BASE_URL = "http://localhost:8000/api"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "TestAdmin123"

def color_print(msg, color="white"):
    print(msg)

def create_dummy_file(filename, content=b"fake content", mime="image/jpeg"):
    with open(filename, "wb") as f:
        f.write(content)
    return filename

def run_test():
    # 1. Login Admin
    print("🔑 Logging in as Admin...")
    resp = requests.post(f"{BASE_URL}/auth/login/admin", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    if resp.status_code != 200:
        color_print(f"Failed to login admin: {resp.text}", "red")
        return
    admin_token = resp.json()["access_token"]
    
    # 2. Create Reviewer
    reviewer_email = "media_test_reviewer@example.com"
    print(f"👤 Creating/Fetching Reviewer: {reviewer_email}")
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # Try to create, ignore if exists
    requests.post(f"{BASE_URL}/admin/reviewers", json={"email": reviewer_email}, headers=headers)
    
    # Get reviewer ID
    resp = requests.get(f"{BASE_URL}/admin/reviewers", headers=headers)
    reviewers = resp.json()
    reviewer = next((r for r in reviewers if r["email"] == reviewer_email), None)
    if not reviewer:
        color_print("Reviewer not found!", "red")
        return
    
    # Ensure active
    if not reviewer.get("is_active") and not reviewer.get("active"):
        # We need to activate functionality if strictly required, but for this test we might need 'active' status to login?
        # Actually our login endpoint checks if active?
        # Let's just assume we can reset password/login or use a known user.
        # Quick hack: If inactive, we can't login easily without email flow.
        # Let's toggle it active via admin if possible? No direct endpoint for that usually.
        # We'll use the 'demo' mode hack if needed, or just rely on 'admin' features?
        # Wait, I can just use the admin token to assign, but I need reviewer token to view.
        # Let's use the 'toggle' endpoint to disable/enable - wait, toggling disables.
        pass

    # Actually, let's just use the 'admin' to assign, and I'll manually login as reviewer if I have creds.
    # Since I don't have reviewer creds easily (dynamic pwd), I'll reset the password as Admin? No, only reviewer can reset.
    # WORKAROUND: I will use the `create_reviewer` return value which contains the temp password in DEMO mode.
    # But I am in PRODUCTION mode (or trying to be).
    # Let's try to reset password via a debug endpoint or just create a new one and capture the output if possible?
    # Actually, `create_reviewer` returns `temporary_password` if successful.
    
    # Let's create a NEW reviewer to get the password
    import time
    new_email = f"media_test_{int(time.time())}@example.com"
    print(f"🆕 Creating NEW Reviewer: {new_email}")
    resp = requests.post(f"{BASE_URL}/admin/reviewers", json={"email": new_email}, headers=headers)
    if resp.status_code not in [200, 201]:
        color_print(f"Failed to create reviewer: {resp.text}", "red")
        return
    
    data = resp.json()
    reviewer_id = data.get("id")
    
    # 2.5 Force Activate & Set Password (Backend Hack for Test)
    print("🛠️ Forcing Reviewer Activation & Password Set (DB Hack)...")
    import sqlite3
    db_path = "d:/projects/projects/server_backend/backend/deepfake_shield.db"
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    # Get Admin Hash
    cur.execute("SELECT password_hash FROM users WHERE email=?", (ADMIN_EMAIL,))
    row = cur.fetchone()
    if not row:
        color_print("Critical: Admin not found in DB for hash copy", "red")
        return
    admin_hash = row[0]
    
    # Update Reviewer
    cur.execute("UPDATE users SET password_hash=?, is_active=1 WHERE email=?", (admin_hash, new_email))
    conn.commit()
    conn.close()
    
    temp_password = ADMIN_PASSWORD # Now matches admin
    print(f"✅ Reviewer ready with password: {temp_password}")

    # Login as Reviewer to activate?
    # Actually, wait, reviewer needs to activate via token first. 
    # Validating activation flow is too complex for this script.
    # Let's just use the 'admin' to create a case, and then verify headers using the 'admin' token?
    # Admin CANNOT view case media via reviewer endpoint.
    
    # OK, I will perform the check using a mocked request or unit test style? No, I need real HTTP.
    # I will rely on the fact that I can't easily login as the new reviewer without activation.
    # Is there an existing reviewer I can use?
    # Let's check `reviewer_login` usage in other scripts.
    # `e2e_full_lifecycle.py` does strict activation.
    
    # Let's use a simpler approach: 
    # I'll temporarily assume there is a logged-in reviewer or I can construct a token if I know the secret?
    # No, that's cheating.
    
    # CORRECT PATH: Create case, upload file. Then use `test_client` if I was in python, but I am outside.
    # I will try to activate the user properly.
    pass

    # 3. Create Case with Image (Manual DB Insert to skip OTP)
    print("📁 Creating Case with Image (DB Hack)...")
    dummy_img = "test_image.jpg"
    create_dummy_file(dummy_img, b"fake image content", "image/jpeg")
    
    # Copy to uploads dir
    base_dir = os.path.dirname(os.path.abspath(__file__))
    uploads_dir = os.path.join(base_dir, "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    target_filename = f"victim_example_com_{dummy_img}"
    import shutil
    shutil.copy(dummy_img, os.path.join(uploads_dir, target_filename))
    
    # Insert Case
    import secrets
    case_id = secrets.token_urlsafe(16)
    import datetime
    
    # Re-open connection if closed (it was closed above)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("INSERT INTO cases (case_id, email, filename, status, created_at) VALUES (?, ?, ?, ?, ?)", 
                (case_id, "victim@example.com", target_filename, "Submitted", datetime.datetime.utcnow()))
    case_int_id = cur.lastrowid
    conn.commit()
    conn.close()
    
    print(f"✅ Case Created Manually: {case_id} (ID: {case_int_id})")

    # 4. Assign to Reviewer (using Admin)
    # We have case_int_id now.
    reviewer_id = data.get("id") # From reviewer creation response
    
    print(f"👉 Assigning Case {case_int_id} to Reviewer {reviewer_id}...")
    resp = requests.post(f"{BASE_URL}/admin/cases/{case_int_id}/assign", json={"reviewer_id": reviewer_id}, headers=headers)
    if resp.status_code != 200:
        color_print(f"Failed to assign: {resp.text}", "red")
        return

    # 5. Activate & Login Reviewer
    # We need the activation token. It's in the specific link log, or we can cheat by querying DB?
    # I can't query DB easily from here without `sqlite3` driver and db path.
    # Let's assume I can use `verify_reviewer_creation.py` logic but it's too heavy.
    
    # ALTERNATIVE:
    # Just check if I can get the media as ADMIN?
    # `reviewer.py` has `get_case_media`.
    # `admin.py` does NOT have media view.
    
    # Let's try to grab the activation token from the server logs? No.
    # Pass - we handled activation via DB hack

    
    # Login
    print("🔑 Logging in as Reviewer...")
    resp = requests.post(f"{BASE_URL}/auth/login/reviewer", json={"email": new_email, "password": temp_password})
    if resp.status_code != 200:
        color_print(f"Reviewer login failed: {resp.text}", "red")
        return
    reviewer_token = resp.json()["access_token"]
    reviewer_headers = {"Authorization": f"Bearer {reviewer_token}"}

    # 6. Fetch Media & Verify
    print("📡 Fetching Media...")
    media_url = f"{BASE_URL}/reviewer/cases/{case_id}/media"
    
    # Request
    resp = requests.get(media_url, headers=reviewer_headers, stream=True)
    
    if resp.status_code != 200:
        color_print(f"Failed to fetch media: {resp.status_code} {resp.text}", "red")
        return

    # Headers Check
    print("--- Headers ---")
    for k, v in resp.headers.items():
        print(f"{k}: {v}")
    print("----------------")
    
    ctype = resp.headers.get("Content-Type")
    cdisp = resp.headers.get("Content-Disposition")
    
    print(f"Content-Type: {ctype}")
    print(f"Content-Disposition: {cdisp}")
    
    if "image/jpeg" in ctype:
        color_print("✅ Content-Type is correct (image/jpeg)", "green")
    else:
        color_print(f"❌ Content-Type mismatch: {ctype}", "red")

    if cdisp and "inline" in cdisp:
        color_print("✅ Content-Disposition is inline", "green")
    else:
        color_print(f"❌ Content-Disposition mismatch: {cdisp}", "red")

    if "no-store" in resp.headers.get("Cache-Control", ""):
        color_print("✅ Cache-Control is no-store", "green")
    
    # Cleanup
    os.remove(dummy_img)

if __name__ == "__main__":
    run_test()
