import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"Health check: {response.status_code} - {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Health check failed: {e}")
        return False

def test_create_reviewer():
    # First, we need to get an admin token. Let's assume there's an admin user
    # For testing, we'll try to create a reviewer directly
    data = {"email": "test.reviewer@example.com"}
    try:
        response = requests.post(f"{BASE_URL}/admin/create-reviewer", json=data)
        print(f"Create reviewer: {response.status_code} - {response.text}")
        return response.status_code == 401  # Should be unauthorized without token
    except Exception as e:
        print(f"Create reviewer failed: {e}")
        return False

if __name__ == "__main__":
    print("Testing authentication system...")

    if test_health():
        print("✓ Health check passed")
    else:
        print("✗ Health check failed")

    if test_create_reviewer():
        print("✓ Create reviewer test passed")
    else:
        print("✗ Create reviewer test failed")