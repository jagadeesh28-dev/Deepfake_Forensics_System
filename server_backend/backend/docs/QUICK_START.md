# Phase 1 Quick Start Guide

**Project:** Morph-Guard / Deepfake Shield  
**Status:** Phase 1 Complete ✅  
**Date:** February 10, 2026

---

## 🚀 Quick Start (60 seconds)

### Terminal 1: Start Backend
```bash
cd ~/projects/server_backend/backend
nohup ./venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 > backend.log 2>&1 &
```
✅ Backend runs on `http://localhost:8000`

### Terminal 2: Start Frontend
```bash
cd ~/projects
npm run dev
```
✅ Frontend runs on `http://localhost:3000`

---

## 📋 Admin Account

**Email:** admin@deepfakeshield.local  
**Password:** Admin@123  
**Role:** Admin  

### Login
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@deepfakeshield.local", "password": "Admin@123"}'
```

---

## 🧪 Test the System

### 1. Test OTP (Email Verification)

**Send OTP:**
```bash
curl -X POST http://localhost:8000/api/otp/send \
  -H "Content-Type: application/json" \
  -d '{"email": "victim@example.com"}'
```

**Get OTP from Database:**
```bash
cd ~/projects/server_backend/backend
sqlite3 deepfake_shield.db "SELECT otp FROM otp_requests WHERE email='victim@example.com' ORDER BY id DESC LIMIT 1;"
```

**Verify OTP:**
```bash
curl -X POST http://localhost:8000/api/otp/verify \
  -H "Content-Type: application/json" \
  -d '{"email": "victim@example.com", "otp": "<OTP_CODE>"}'
```

### 2. Test File Upload

**Prerequisites:** OTP must be verified first!

```bash
echo "Test deepfake video" > test_video.mp4

curl -X POST http://localhost:8000/api/upload \
  -F "email=victim@example.com" \
  -F "file=@test_video.mp4"
```

**Response:**
```json
{
  "success": true,
  "case_id": 1,
  "message": "File uploaded successfully"
}
```

### 3. Test Admin Case Viewing

```bash
# First, login to get token
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@deepfakeshield.local", "password": "Admin@123"}' \
  | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

# Get all cases
curl -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/admin/cases
```

### 4. Create a Test Reviewer

```bash
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@deepfakeshield.local", "password": "Admin@123"}' \
  | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

curl -X POST http://localhost:8000/api/admin/create-reviewer \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"email": "reviewer@example.com"}'
```

---

## 📁 Project Structure

```
~/projects/
├── app/                              # Next.js Frontend
│   ├── page.tsx                     # Home page
│   ├── layout.tsx                   # Root layout
│   ├── admin/
│   │   ├── login/page.tsx          # Admin login
│   │   └── dashboard/page.tsx      # Admin dashboard
│   ├── reviewer/
│   │   ├── login/page.tsx          # Reviewer login
│   │   ├── activate/page.tsx       # Reviewer activation
│   │   ├── dashboard/page.tsx      # Reviewer dashboard
│   │   └── case/[id]/page.tsx      # Case review
│   ├── case/
│   │   ├── page.tsx                # Cases list
│   │   └── [id]/page.tsx           # Case details
│   ├── upload/page.tsx             # Upload form
│   └── _components/                # Reusable components
│
└── server_backend/backend/          # FastAPI Backend
    ├── app/
    │   ├── main.py                 # FastAPI app
    │   ├── database.py             # SQLAlchemy setup
    │   ├── models/                 # ORM models
    │   │   ├── __init__.py
    │   │   └── case.py
    │   ├── models_legacy.py        # User, OTP, Review, AuditLog
    │   └── routes/                 # API endpoints
    │       ├── auth.py             # Authentication
    │       ├── otp.py              # OTP endpoints
    │       ├── admin.py            # Admin operations
    │       ├── reviewer.py         # Reviewer operations
    │       ├── upload.py           # File upload
    │       └── admin_additions.py  # Admin features
    ├── deepfake_shield.db          # SQLite database
    ├── uploads/                    # Uploaded files
    ├── .env                        # Environment config
    └── venv/                       # Python virtual env
```

---

## 🔧 Environment Variables

**File:** `~/projects/server_backend/backend/.env`

```env
# SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=jagadeeshking28@gmail.com
SMTP_PASSWORD=<APP_PASSWORD>

# JWT Configuration
SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=0.5

# Database
DATABASE_URL=sqlite:///./deepfake_shield.db

# CORS
CORS_ORIGINS=http://localhost:3000
```

---

## 🗄️ Database Access

### View Database Using SQLite CLI
```bash
cd ~/projects/server_backend/backend
sqlite3 deepfake_shield.db

# In SQLite shell:
.tables                    # View all tables
SELECT * FROM cases;       # View all cases
SELECT * FROM users;       # View all users
SELECT * FROM otp_requests;  # View OTP logs
.quit                      # Exit
```

### Common Queries

**View All Cases:**
```sql
SELECT id, email, filename, status, created_at FROM cases;
```

**View Users:**
```sql
SELECT id, email, role, is_active FROM users;
```

**View OTP Requests:**
```sql
SELECT email, otp, verified, expires_at FROM otp_requests ORDER BY id DESC LIMIT 5;
```

**Count Cases by Status:**
```sql
SELECT status, COUNT(*) FROM cases GROUP BY status;
```

---

## 📊 API Endpoints Summary

### OTP Endpoints
- `POST /api/otp/send` - Generate OTP
- `POST /api/otp/verify` - Verify OTP

### Auth Endpoints
- `POST /api/auth/login` - Login (admin/reviewer)
- `GET /api/auth/me` - Get current user info

### Admin Endpoints
- `GET /api/admin/cases` - View all cases
- `POST /api/admin/create-reviewer` - Create reviewer account

### Upload Endpoint
- `POST /api/upload` - Upload media file

### Reviewer Endpoints
- `POST /api/reviewer/activate` - Activate account
- `GET /api/reviewer/cases` - Get assigned cases
- `POST /api/reviewer/decision` - Submit review decision

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Kill existing process if needed
kill -9 <PID>

# Check Python environment
cd ~/projects/server_backend/backend
source venv/bin/activate
python -c "import sqlalchemy; print('OK')"
```

### Frontend won't start
```bash
# Clear cache and reinstall
cd ~/projects
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Database issues
```bash
# Backup database
cp ~/projects/server_backend/backend/deepfake_shield.db \
   ~/projects/server_backend/backend/deepfake_shield.db.backup

# Reset database (WARNING: deletes all data)
rm ~/projects/server_backend/backend/deepfake_shield.db
# Next time you start the backend, it will create a new database
```

### OTP not working
```bash
# Check SMTP configuration in .env
# Verify email credentials
# Check Gmail app-specific password if 2FA enabled
# Review backend logs: tail -f ~/projects/server_backend/backend/backend.log
```

---

## 📝 Logs

### Backend Logs
```bash
tail -f ~/projects/server_backend/backend/backend.log
```

### Frontend Logs
Watch the terminal where `npm run dev` is running

### Combined View
```bash
# Terminal 1
tail -f ~/projects/server_backend/backend/backend.log

# Terminal 2
cd ~/projects && npm run dev
```

---

## 🚀 Next Steps (Phase 2)

After Phase 1 is complete, Phase 2 will add:

1. **AI Model Integration**
   - Connect to deepfake detection API
   - Send uploaded videos for analysis

2. **Review Dashboard**
   - Display analysis results to reviewers
   - Show confidence scores and decision options

3. **Decision Workflow**
   - Reviewers can approve/reject findings
   - Store decisions in database

4. **Reporting**
   - Generate reports on analysis and decisions
   - Audit trail of all actions

---

## 📚 Documentation Files

- `PHASE_1_COMPLETION_REPORT.md` - Detailed Phase 1 report
- `PHASE_1_TEST_RESULTS.md` - All test results and workflows
- `README.md` - Project overview
- `.env` - Environment configuration

---

## ✅ Phase 1 Status

**Completion:** 100% ✅

- ✅ Environment setup
- ✅ Database schema (6 tables)
- ✅ Backend FastAPI server
- ✅ Frontend Next.js pages
- ✅ OTP authentication
- ✅ File upload system
- ✅ Case management
- ✅ Reviewer account creation
- ✅ Admin dashboard endpoints
- ✅ Complete end-to-end workflows tested

**Ready for Phase 2 AI Integration** 🚀

