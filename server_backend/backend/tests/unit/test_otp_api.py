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
Test OTP email sending via backend API (simulates web request)
"""

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import requests

BASE_URL = "http://localhost:8000"

def test_otp_email_via_api():
    """Test OTP email sending through the backend API"""
    
    print("\n" + "="*70)
    print("🧪 TEST: OTP EMAIL VIA BACKEND API (Simulates Web Request)")
    print("="*70 + "\n")
    
    # Test parameters
    test_email = "jagadeeshking28@gmail.com"
    
    print(f"📧 Test Email: {test_email}")
    print(f"🔗 API Endpoint: POST {BASE_URL}/api/otp/send")
    print()
    
    # Step 1: Send OTP
    print("Step 1: Sending OTP via API...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/otp/send",
            json={"email": test_email},
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success"):
                print("✅ OTP send request SUCCEEDED")
                print("   - Email backend processed the request")
                print("   - Response: " + result.get("message", "OTP sent successfully"))
                return True
            else:
                print("❌ OTP send request FAILED")
                print("   - Backend returned success=false")
                return False
        else:
            error_detail = response.json().get("detail", "Unknown error")
            print(f"❌ OTP send request FAILED")
            print(f"   - Status: {response.status_code}")
            print(f"   - Error: {error_detail}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ FAILED: Cannot connect to backend (http://localhost:8000)")
        print("   - Is the backend running?")
        print("   - Run: cd /home/jagadeesh/projects/server_backend/backend")
        print("   - Run: /home/jagadeesh/projects/.venv/bin/python -m uvicorn app.main:app --reload")
        return False
    except requests.exceptions.Timeout:
        print("❌ FAILED: Backend request timed out (>10s)")
        return False
    except Exception as e:
        print(f"❌ FAILED: {type(e).__name__}: {e}")
        return False

if __name__ == "__main__":
    success = test_otp_email_via_api()
    
    print("\n" + "="*70)
    if success:
        print("✅ ALL TESTS PASSED - OTP email sending works via API!")
        print("="*70)
        sys.exit(0)
    else:
        print("❌ TESTS FAILED - Check backend logs and fix issues")
        print("="*70)
        sys.exit(1)
