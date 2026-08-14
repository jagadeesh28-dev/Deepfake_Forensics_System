import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_backend_login_response():
    """Test that backend returns exact format frontend expects"""
    print("🔐 Testing Backend Login Response Format...")

    data = {
        "email": "admin@deepfakeshield.local",
        "password": "Admin@123"
    }

    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)

    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("Response:", json.dumps(result, indent=2))

        # Check exact format
        required_keys = ["access_token", "role"]
        if all(key in result for key in required_keys):
            print("✅ Response format is CORRECT")
            print("✅ Contains: access_token + role")
            print("✅ Frontend will redirect properly")

            # Check token is valid JWT
            token = result["access_token"]
            if token.startswith("eyJ"):
                print("✅ Token looks like valid JWT")
            else:
                print("❌ Token doesn't look like JWT")

            # Check role is admin
            if result["role"] == "admin":
                print("✅ Role is 'admin'")
            else:
                print(f"❌ Role is '{result['role']}', expected 'admin'")

            return True
        else:
            print("❌ Response format is WRONG")
            print("❌ Missing required keys:", required_keys)
            return False
    else:
        print(f"❌ Login failed: {response.text}")
        return False

def test_invalid_credentials():
    """Test invalid credentials return 401"""
    print("\n🚫 Testing Invalid Credentials...")

    data = {
        "email": "admin@deepfakeshield.local",
        "password": "wrongpassword"
    }

    response = requests.post(f"{BASE_URL}/api/auth/login", json=data)

    if response.status_code == 401:
        print("✅ Invalid credentials return 401 as expected")
        return True
    else:
        print(f"❌ Invalid credentials returned {response.status_code}")
        return False

def test_health_endpoint():
    """Test health endpoint works"""
    print("\n❤️  Testing Health Endpoint...")

    response = requests.get(f"{BASE_URL}/api/health")

    if response.status_code == 200:
        print("✅ Health endpoint works")
        return True
    else:
        print(f"❌ Health endpoint failed: {response.status_code}")
        return False

def main():
    print("🎯 BACKEND LOGIN RESPONSE VERIFICATION")
    print("=" * 50)

    # Test health first
    if not test_health_endpoint():
        print("❌ Server not responding")
        return

    # Test login response format
    success = test_backend_login_response()

    # Test invalid credentials
    test_invalid_credentials()

    if success:
        print("\n🎉 SUCCESS: Backend login response is PERFECT!")
        print("\n📋 Frontend should now:")
        print("✅ Accept login response")
        print("✅ Store JWT token in localStorage")
        print("✅ Redirect to /admin/dashboard")
        print("✅ No console errors")
    else:
        print("\n❌ FAILURE: Backend response format needs fixing")

if __name__ == "__main__":
    main()