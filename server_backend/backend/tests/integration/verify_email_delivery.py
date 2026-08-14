import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import requests
import sys

BASE_URL = "http://localhost:8000"

def log_error(msg):
    print(f"❌ {msg}")
    sys.exit(1)

def run():
    print("🔹 Authenticating as Admin...")
    login_resp = requests.post(
        f"{BASE_URL}/api/auth/login/admin",
        json={"email": "admin@example.com", "password": "TestAdmin123"}
    )
    if login_resp.status_code != 200:
        log_error(f"Login failed: {login_resp.text}")
    
    token = login_resp.json()["access_token"]
    print("✅ Admin authenticated")

    print("🔹 Creating Reviewer (Triggering Email)...")
    # Use a unique email to avoid "already exists" error
    import time
    email = f"reviewer_test_{int(time.time())}@example.com"
    
    resp = requests.post(
        f"{BASE_URL}/api/admin/reviewers",
        json={"email": email, "name": "Email Test User"},
        headers={"Authorization": f"Bearer {token}"}
    )

    if resp.status_code == 201:
        print(f"✅ Reviewer created: {email}")
        print("👉 CHECK BACKEND LOGS NOW for 'Email sent' message.")
        data = resp.json()
        if "temporary_password" in data:
            print(f"⚠️  WARNING: Temporary password returned in response! (Is DEMO_MODE still on?)")
        else:
            print("secure: Password NOT returned (Correct for Production)")
    else:
        print(f"❌ Creation failed: {resp.status_code} - {resp.text}")

if __name__ == "__main__":
    run()
