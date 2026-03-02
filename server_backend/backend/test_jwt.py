#!/usr/bin/env python3
"""
Test JWT authentication functionality
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8001"

def test_jwt_auth():
    print("Testing JWT Authentication...")

    # Test login
    login_data = {
        "email": "admin@system.local",
        "password": "Admin@123"
    }

    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    print(f"Login status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print("✅ Login successful!")
        print(f"Token type: {data.get('token_type')}")
        print(f"Role: {data.get('role')}")
        print(f"Token: {data.get('access_token')[:50]}...")

        # Test token structure
        token = data.get('access_token')
        if token and len(token.split('.')) == 3:
            print("✅ JWT token format is correct")
        else:
            print("❌ Invalid JWT token format")

        return True
    else:
        print(f"❌ Login failed: {response.text}")
        return False

def test_health():
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Health check: {response.status_code}")
    return response.status_code == 200

if __name__ == "__main__":
    if test_health():
        test_jwt_auth()
    else:
        print("Server not running")