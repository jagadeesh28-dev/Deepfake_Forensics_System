import os
import sys

# Ensure backend root is in sys.path for relocated test/tool scripts
_current_dir = os.path.dirname(os.path.abspath(__file__))
_backend_root = os.path.abspath(os.path.join(_current_dir, "..", ".."))
if _backend_root not in sys.path:
    sys.path.insert(0, _backend_root)
os.chdir(_backend_root)

import requests
import time

print('Testing Complete Authentication System...')

# Test health endpoint
try:
    response = requests.get('http://127.0.0.1:8000/api/health')
    print('Health status:', response.status_code)
    print('Health response:', response.json())
except Exception as e:
    print('Health error:', e)

# Test admin login
try:
    response = requests.post('http://127.0.0.1:8000/api/auth/login', json={
        "email": "admin@system.local",
        "password": "Admin@123"
    })
    print('Admin login status:', response.status_code)
    if response.status_code == 200:
        admin_token = response.json()['access_token']
        print('Admin login successful, got token')
    else:
        print('Admin login response:', response.json())
except Exception as e:
    print('Admin login error:', e)

# Test create reviewer (with JWT token)
if 'admin_token' in locals():
    try:
        headers = {'Authorization': f'Bearer {admin_token}'}
        response = requests.post('http://127.0.0.1:8000/api/admin/create-reviewer',
                               json={"email": "reviewer1@test.com"},
                               headers=headers)
        print('Create reviewer status:', response.status_code)
        print('Create reviewer response:', response.json())
    except Exception as e:
        print('Create reviewer error:', e)

# Test reviewer activation (we would need the token from email, but for testing we'll simulate)
# For now, let's check if the reviewer was created in the database

# Test OTP send
try:
    response = requests.post('http://127.0.0.1:8000/api/otp/send', json={
        "email": "victim@test.com"
    })
    print('OTP send status:', response.status_code)
    print('OTP send response:', response.json())
except Exception as e:
    print('OTP send error:', e)

# Test upload without OTP verification (should fail)
try:
    with open('test_file.txt', 'rb') as f:
        files = {'file': ('test_file.txt', f, 'text/plain')}
        data = {'email': 'victim@test.com'}
        response = requests.post('http://127.0.0.1:8000/api/upload', files=files, data=data)
    print('Upload without OTP status:', response.status_code)
    print('Upload without OTP response:', response.json())
except Exception as e:
    print('Upload without OTP error:', e)

# Test reviewer login (should fail - not activated)
try:
    response = requests.post('http://127.0.0.1:8000/api/auth/login', json={
        "email": "reviewer1@test.com",
        "password": "somepassword"
    })
    print('Reviewer login (before activation) status:', response.status_code)
    print('Reviewer login (before activation) response:', response.json())
except Exception as e:
    print('Reviewer login (before activation) error:', e)

print('Testing completed!')