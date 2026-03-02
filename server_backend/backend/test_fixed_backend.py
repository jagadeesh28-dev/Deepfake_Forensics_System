#!/usr/bin/env python3
"""
Test the fixed backend endpoints
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8001"

def test_login():
    print("Testing login...")
    data = {"email": "admin@system.local", "password": "Admin@123"}
    response = requests.post(f"{BASE_URL}/auth/login", json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print("✅ Login successful")
        return response.json()
    else:
        print(f"❌ Login failed: {response.text}")
        return None

def test_otp():
    print("Testing OTP send...")
    data = {"email": "test@example.com"}
    response = requests.post(f"{BASE_URL}/otp/send-otp", json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        if result.get("status") == "sent":
            print("✅ OTP sent successfully")
            return True
        else:
            print(f"❌ OTP failed: {result}")
            return False
    else:
        print(f"❌ OTP request failed: {response.text}")
        return False

def test_create_reviewer():
    print("Testing reviewer creation...")
    import time
    unique_email = f"reviewer{int(time.time())}@example.com"
    data = {"email": unique_email}
    response = requests.post(f"{BASE_URL}/admin/create-reviewer", json=data)
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        if result.get("status") == "reviewer_created":
            print("✅ Reviewer created successfully")
            return True
        else:
            print(f"❌ Reviewer creation failed: {result}")
            return False
    else:
        print(f"❌ Reviewer creation request failed: {response.text}")
        return False

if __name__ == "__main__":
    print("Testing Fixed FastAPI Backend...")
    print("=" * 40)

    # Test login
    login_result = test_login()
    print()

    # Test OTP
    otp_result = test_otp()
    print()

    # Test reviewer creation
    reviewer_result = test_create_reviewer()
    print()

    print("=" * 40)
    print("SUMMARY:")
    print(f"Login: {'✅' if login_result else '❌'}")
    print(f"OTP: {'✅' if otp_result else '❌'}")
    print(f"Reviewer: {'✅' if reviewer_result else '❌'}")

    if login_result and otp_result and reviewer_result:
        print("🎉 ALL TESTS PASSED!")
    else:
        print("❌ Some tests failed")