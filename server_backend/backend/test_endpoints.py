import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("Testing API endpoints...")

    # Test OTP send
    print("\n1. Testing OTP send...")
    try:
        response = requests.post(f"{BASE_URL}/api/otp/send", json={"email": "test@example.com"})
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ OTP send successful")
            result = response.json()
            print(f"Response: {result}")
        else:
            print(f"✗ OTP send failed: {response.text}")
    except Exception as e:
        print(f"✗ OTP send error: {e}")

    # Test admin login
    print("\n2. Testing admin login...")
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "email": "admin@deepfakeshield.local",
            "password": "Admin@123"
        })
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Admin login successful")
            result = response.json()
            token = result.get("access_token", "")
            print(f"Token received: {token[:50]}...")
        else:
            print(f"✗ Admin login failed: {response.text}")
    except Exception as e:
        print(f"✗ Admin login error: {e}")

    # Test health endpoint
    print("\n3. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print("✓ Health check successful")
        else:
            print(f"✗ Health check failed: {response.text}")
    except Exception as e:
        print(f"✗ Health check error: {e}")

if __name__ == "__main__":
    test_endpoints()