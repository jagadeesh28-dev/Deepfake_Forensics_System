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
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

BASE_URL = "http://localhost:8000"

def test_admin_login():
    """Test admin login and get JWT token"""
    data = {
        "email": "admin@example.com",
        "password": "admin123"
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=data)
        if response.status_code == 200:
            result = response.json()
            print("✓ Admin login successful")
            return result.get("access_token")
        else:
            print(f"✗ Admin login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"✗ Admin login error: {e}")
        return None

def test_create_reviewer(token):
    """Test creating a reviewer with admin token"""
    headers = {"Authorization": f"Bearer {token}"}
    data = {"email": "new.reviewer@example.com"}

    try:
        response = requests.post(f"{BASE_URL}/admin/create-reviewer", json=data, headers=headers)
        if response.status_code == 200:
            result = response.json()
            print("✓ Reviewer creation successful")
            return result
        else:
            print(f"✗ Reviewer creation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"✗ Reviewer creation error: {e}")
        return None

def test_reviewer_activation(activation_token):
    """Test reviewer account activation"""
    data = {"token": activation_token}
    try:
        response = requests.post(f"{BASE_URL}/reviewer/activate", json=data)
        if response.status_code == 200:
            print("✓ Reviewer activation successful")
            return True
        else:
            print(f"✗ Reviewer activation failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Reviewer activation error: {e}")
        return False

def test_reviewer_login():
    """Test reviewer login with temporary password"""
    # First, we need to know what the temporary password was
    # For this test, let's assume it was generated and we know it
    # In a real scenario, this would come from the email
    data = {
        "email": "new.reviewer@example.com",
        "password": "temp_password_here"  # This would be from the email
    }
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=data)
        if response.status_code == 403 and "Password reset required" in response.text:
            print("✓ Reviewer login correctly requires password reset")
            return True
        else:
            print(f"? Reviewer login response: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Reviewer login error: {e}")
        return False

def main():
    print("Testing Complete Authentication Flow")
    print("=" * 40)

    # Test admin login
    admin_token = test_admin_login()
    if not admin_token:
        print("Cannot continue without admin token")
        return

    # Test reviewer creation
    reviewer_data = test_create_reviewer(admin_token)
    if not reviewer_data:
        print("Cannot continue without reviewer creation")
        return

    activation_token = reviewer_data.get("activation_token")
    if activation_token:
        # Test reviewer activation
        if test_reviewer_activation(activation_token):
            print("✓ Activation flow working")
        else:
            print("✗ Activation flow failed")

    # Test reviewer login (would need the temp password from email)
    # test_reviewer_login()

    print("\nAuthentication system test completed!")

if __name__ == "__main__":
    main()