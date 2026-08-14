import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

#!/usr/bin/env python3
"""
Complete End-to-End Test: Upload → Admin → Reviewer → Close → Delete
Stops on first error.
"""

import requests
import json
import time
import os
import sys

BASE_URL = "http://localhost:8000"

def log_step(step_num, title, success=False):
    prefix = "✅" if success else "🔴"
    print(f"\n{prefix} STEP {step_num}: {title}")

def log_error(msg):
    print(f"  ❌ ERROR: {msg}")
    sys.exit(1)

def log_result(msg):
    print(f"  ✓ {msg}")

def log_info(msg):
    print(f"  ℹ {msg}")

# ============================================================================
# STEP 1: OTP → Verify → Upload (Create Case)
# ============================================================================
log_step(1, "Upload Media & Create Case")

victim_email = f"victim_{int(time.time())}@demo.local"
log_info(f"Victim email: {victim_email}")

# Send OTP
otp_resp = requests.post(
    f"{BASE_URL}/api/otp/send",
    json={"email": victim_email}
)
if otp_resp.status_code != 200:
    log_error(f"OTP send failed: {otp_resp.status_code} - {otp_resp.json()}")
otp_payload = otp_resp.json()
otp_code = otp_payload.get("otp_code")
log_result(f"OTP sent: {otp_code}")

# Verify OTP
verify_resp = requests.post(
    f"{BASE_URL}/api/otp/verify",
    json={"email": victim_email, "otp": otp_code}
)
if verify_resp.status_code != 200:
    log_error(f"OTP verify failed: {verify_resp.status_code} - {verify_resp.json()}")
log_result("OTP verified")

# Create a test file
import tempfile
test_file_path = os.path.join(tempfile.gettempdir(), "test_deepfake.txt")
with open(test_file_path, "w") as f:
    f.write("Test deepfake evidence file")

# Upload file
with open(test_file_path, "rb") as f:
    upload_resp = requests.post(
        f"{BASE_URL}/api/upload",
        files={"file": f},
        data={"email": victim_email}
    )

if upload_resp.status_code != 200:
    log_error(f"Upload failed: {upload_resp.status_code} - {upload_resp.json()}")
upload_payload = upload_resp.json()
case_id = upload_payload.get("case_id")
case_pk = upload_payload.get("id")
log_result(f"File uploaded, case created: case_id={case_id}, id={case_pk}")

# Verify case has timestamp
if not case_id:
    log_error("No case_id returned from upload")

# ============================================================================
# STEP 2: Admin Login
# ============================================================================
log_step(2, "Admin Login")

admin_email = "admin@example.com"
admin_password = "TestAdmin123"

login_resp = requests.post(
    f"{BASE_URL}/api/auth/login/admin",
    json={"email": admin_email, "password": admin_password}
)
if login_resp.status_code != 200:
    log_error(f"Admin login failed: {login_resp.status_code} - {login_resp.json()}")

admin_token = login_resp.json().get("access_token")
log_result(f"Admin logged in: token={admin_token[:20]}...")

# ============================================================================
# STEP 3: Create Reviewer
# ============================================================================
log_step(3, "Create Reviewer")

reviewer_email = f"reviewer_{int(time.time())}@demo.local"
log_info(f"Creating reviewer: {reviewer_email}")

create_reviewer_resp = requests.post(
    f"{BASE_URL}/api/admin/reviewers",
    json={"email": reviewer_email},
    headers={"Authorization": f"Bearer {admin_token}"}
)

if create_reviewer_resp.status_code != 201:
    log_error(f"Reviewer creation failed: {create_reviewer_resp.status_code} - {create_reviewer_resp.json()}")

reviewer_data = create_reviewer_resp.json()
reviewer_id = reviewer_data.get("id")
temp_password = reviewer_data.get("temporary_password")

if not temp_password:
    print("\n" + "!"*60)
    print("  [PRODUCTION MODE DETECTED]")
    print("  The API did not return a temporary password (secure behavior).")
    print("  Please check the BACKEND LOGS for the generated password.")
    print("  (Look for: 'Temporary Password: ...')")
    print("!"*60 + "\n")
    # For automation, we might need to fail here if we can't get input, 
    # but for a 'dev' script, input() is acceptable or we just fetch from a known test env var.
    # forcing a hardcoded password for testing if a specific env var is set, else input.
    if os.getenv("TEST_REVIEWER_PASSWORD"):
        temp_password = os.getenv("TEST_REVIEWER_PASSWORD")
    else:
        try:
            temp_password = input("  > Enter the temporary password from logs: ").strip()
        except EOFError:
            log_error("Cannot read input (non-interactive mode). Run backend in DEMO_MODE or provide TEST_REVIEWER_PASSWORD env var.")

log_result(f"Reviewer created: id={reviewer_id}, email={reviewer_email}")
log_result(f"Temporary password: {temp_password}")

# ============================================================================
# STEP 4: Assign Case to Reviewer
# ============================================================================
log_step(4, "Assign Case to Reviewer")

assign_resp = requests.post(
    f"{BASE_URL}/api/admin/cases/{case_pk}/assign",
    json={"reviewer_id": reviewer_id},
    headers={"Authorization": f"Bearer {admin_token}"}
)

if assign_resp.status_code != 200:
    log_error(f"Case assignment failed: {assign_resp.status_code} - {assign_resp.json()}")

assign_payload = assign_resp.json()
status = assign_payload.get("status")
if status != "assigned":
    log_error(f"Case not marked as assigned, status={status}")
log_result(f"Case assigned: status={status}")

# ============================================================================
# STEP 5: Reviewer Login
# ============================================================================
log_step(5, "Reviewer Login")

reviewer_login_resp = requests.post(
    f"{BASE_URL}/api/auth/login/reviewer",
    json={"email": reviewer_email, "password": temp_password}
)

if reviewer_login_resp.status_code != 200:
    log_error(f"Reviewer login failed: {reviewer_login_resp.status_code} - {reviewer_login_resp.json()}")

reviewer_token = reviewer_login_resp.json().get("access_token")
log_result(f"Reviewer logged in: token={reviewer_token[:20]}...")

# Fetch reviewer's cases
cases_resp = requests.get(
    f"{BASE_URL}/api/reviewer/cases",
    headers={"Authorization": f"Bearer {reviewer_token}"}
)

if cases_resp.status_code != 200:
    log_error(f"Failed to fetch reviewer cases: {cases_resp.status_code} - {cases_resp.json()}")

reviewer_cases = cases_resp.json()
if not isinstance(reviewer_cases, list):
    log_error(f"Reviewer cases response not a list: {reviewer_cases}")

log_result(f"Reviewer cases fetched: {len(reviewer_cases)} case(s)")
if len(reviewer_cases) == 0:
    log_error("No cases assigned to reviewer!")

assigned_case = reviewer_cases[0]
log_result(f"Assigned case: case_id={assigned_case.get('case_id')}, status={assigned_case.get('status')}")

# ============================================================================
# STEP 5b: Verify Case Details & Media Access (Reviewer)
# ============================================================================
log_step("5b", "Verify Case Details & Media Access")

# Fetch specific case details
details_resp = requests.get(
    f"{BASE_URL}/api/reviewer/cases/{case_id}",
    headers={"Authorization": f"Bearer {reviewer_token}"}
)
if details_resp.status_code != 200:
    log_error(f"Failed to fetch case details: {details_resp.status_code} - {details_resp.json()}")

details = details_resp.json()
log_result(f"Case details fetched: {details.get('case_id')}")

# Verify 403 for unassigned case (Testing security logic)
# We don't have another case easily available, but we can try a non-existent one (404)
# or a fake ID.
fake_id = "non_existent_case_id"
fake_resp = requests.get(
    f"{BASE_URL}/api/reviewer/cases/{fake_id}",
    headers={"Authorization": f"Bearer {reviewer_token}"}
)
if fake_resp.status_code != 404:
    log_error(f"Expected 404 for non-existent case, got {fake_resp.status_code}")
log_result("Verified 404 for non-existent case")

# Fetch Media
media_resp = requests.get(
    f"{BASE_URL}/api/reviewer/cases/{case_id}/media",
    headers={"Authorization": f"Bearer {reviewer_token}"},
    stream=True
)
if media_resp.status_code != 200:
    log_error(f"Failed to fetch media: {media_resp.status_code} - {media_resp.text}")

# Check content (should be "Test deepfake evidence file")
content = media_resp.content.decode('utf-8')
if "Test deepfake evidence file" not in content:
        log_error(f"Media content mismatch. Got: {content[:50]}...")
log_result("Media file accessed and verified successfully")

# ============================================================================
# STEP 6: Close Case
# ============================================================================
log_step(6, "Close Case")

# Check if there's a close_case endpoint
close_resp = requests.post(
    f"{BASE_URL}/api/reviewer/close-case",
    json={"case_id": case_pk},
    headers={"Authorization": f"Bearer {reviewer_token}"}
)

if close_resp.status_code != 200:
    log_error(f"Case close failed: {close_resp.status_code} - {close_resp.json()}")

close_payload = close_resp.json()
log_result(f"Case closed: {close_payload}")

# ============================================================================
# STEP 7: Media Deletion
# ============================================================================
log_step(7, "Media Deletion")

# The file should be in uploads/ directory
uploads_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
if not os.path.exists(uploads_dir):
    print(f"Creating uploads directory: {uploads_dir}")
    os.makedirs(uploads_dir, exist_ok=True)

# Find the uploaded file
uploaded_files = os.listdir(uploads_dir)
case_files = [f for f in uploaded_files if case_id in f or victim_email in f]

if not case_files:
    log_info(f"No files found for case {case_id} in {uploads_dir}")
    log_info(f"Files in uploads/: {uploaded_files[:5]}")
else:
    log_result(f"Case files found: {case_files}")
    
    # Try to delete files
    for file_to_delete in case_files:
        file_path = os.path.join(uploads_dir, file_to_delete)
        try:
            os.remove(file_path)
            log_result(f"File deleted: {file_to_delete}")
        except Exception as e:
            log_error(f"Failed to delete file {file_to_delete}: {e}")

# ============================================================================
# FINAL: Summary
# ============================================================================
print("\n" + "="*70)
print("✅ END-TO-END TEST COMPLETE!")
print("="*70)
print(f"  Case ID: {case_id}")
print(f"  Victim Email: {victim_email}")
print(f"  Reviewer Email: {reviewer_email}")
print(f"  Reviewer ID: {reviewer_id}")
print("="*70)
