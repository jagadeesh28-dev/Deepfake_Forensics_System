# 🛡️ Deepfake Shield v1.0

> **AI-Powered Non-Consensual Deepfake Detection, Case Management & Takedown Platform**  
> Production-grade cyber-forensics system for victims of synthetic media abuse.

---

## 🎯 Overview

**Deepfake Shield** is a full-stack, production-ready platform designed to help victims of non-consensual AI-generated synthetic media (deepfakes). It provides an end-to-end workflow from victim intake to platform takedown — with immutable audit trails, AI forensic analysis, legal complaint generation, and a human-in-the-loop reviewer system.

The system is built with safety, legal integrity, and victim privacy as first-class constraints.

---

## ✨ Core Features

| Feature | Description |
|---|---|
| 🔐 **OTP-Gated Upload** | Victims authenticate via 6-digit OTP email before uploading media |
| 🤖 **AI Forensic Pipeline** | Xception-based deepfake detector + perceptual hashing (pHash) + SHA-256 integrity |
| 🔍 **Content Risk Engine** | Classifies sexual content, fuses deepfake + sexual risk into priority score (LOW → CRITICAL) |
| 🌐 **Origin Intelligence** | Tracks exact duplicates and near-duplicates across all uploaded media |
| 📡 **External Discovery** | OSINT-based detection of media circulating on Telegram, Instagram, adult indexes, WhatsApp |
| 👤 **Reviewer Dashboard** | Secure media streaming (no download), watermark, timeline view, decision submission |
| ✅ **Victim Consent Gate** | One-time secure token — takedowns are legally blocked without explicit victim consent |
| 📄 **Legal PDF Complaint** | Auto-generated PDF with AI analysis, external evidence, hash chain, and full timeline |
| 🚫 **Takedown Automation** | Human-in-the-loop takedown preparation + evidence ZIP bundle per platform |
| 🔒 **Immutable Timeline** | Every system event logged chronologically and locked against mutation |
| 🧹 **Case Closure & GDPR** | Media physically deleted from disk on case close; intelligence data preserved for pattern detection |

---

## 🏛️ System Architecture

```
Victim (Browser/Email)
    │
    ▼
OTP Authentication ──► Upload API ──► AI Forensics Worker (Background)
                                              │
                        ┌─────────────────────┼─────────────────────┐
                        ▼                     ▼                     ▼
                  Hash Tracker         Image Analyzer        Content Classifier
                (SHA-256 + pHash)   (Xception Model)      (Sexual Risk Engine)
                        │                     │                     │
                        └─────────────────────┴─────────────────────┘
                                              │
                                    Origin Intelligence
                                  + External Discovery
                                              │
                                       Timeline Logger
                                              │
                              ┌───────────────┴────────────────┐
                              ▼                                ▼
                      Admin Dashboard                  Reviewer Dashboard
                   (Case Assignment)              (Secure View + Decision)
                              │                                │
                              └────────────┬───────────────────┘
                                           ▼
                                  Victim Consent Email
                                  (One-Time Token Gate)
                                           │
                               ┌───────────┴────────────┐
                               ▼                        ▼
                         PDF Generation           Takedown Prepare
                       (Legal Complaint)         (Evidence Bundle)
                               │                        │
                               └───────────┬────────────┘
                                           ▼
                                  Case Closure (GDPR)
```

---

## 🗂️ Project Structure

```
deepfake-shield/
├── app/                          # Next.js 14 Frontend (App Router)
│   ├── reviewer/                 # Reviewer portal pages
│   ├── admin/                    # Admin dashboard pages
│   └── victim/                   # Victim-facing pages
│
├── server_backend/backend/
│   ├── app/
│   │   ├── main.py               # FastAPI entrypoint (SMTP validated at startup)
│   │   ├── routes/
│   │   │   ├── otp.py            # OTP send/verify
│   │   │   ├── upload.py         # Media upload + case creation
│   │   │   ├── reviewer.py       # Reviewer decisions, media stream, case close
│   │   │   ├── admin.py          # Reviewer management, case assignment
│   │   │   ├── victim.py         # Consent token validation
│   │   │   └── takedowns.py      # Takedown prepare/bundle/submit
│   │   ├── ai/
│   │   │   ├── ai_worker.py      # Full AI pipeline orchestrator (background task)
│   │   │   ├── image_analyzer.py # Xception deepfake model + hash-verified loading
│   │   │   ├── video_analyzer.py # Video tamper analysis
│   │   │   ├── content_classifier.py  # Sexual content risk scoring
│   │   │   ├── origin_tracker.py # Exact + near-duplicate tracking
│   │   │   └── external_discovery.py  # OSINT platform discovery
│   │   ├── agents/
│   │   │   └── complaint.py      # PDF legal complaint generator (fpdf2)
│   │   ├── intelligence/
│   │   │   ├── timeline_logger.py     # Immutable event logger
│   │   │   └── timeline_builder.py    # Timeline reader for UI/PDF
│   │   ├── models/               # SQLAlchemy ORM models
│   │   │   ├── case.py
│   │   │   ├── ai_analysis.py    # Deepfake + sexual risk + origin fields
│   │   │   ├── model_registry.py # AI model version + hash verification registry
│   │   │   ├── timeline.py
│   │   │   ├── external_origin.py
│   │   │   ├── takedown.py
│   │   │   └── origin.py
│   │   └── takedown/
│   │       └── bundle.py         # Evidence ZIP builder
│   │
│   ├── verify_production_validation.py  # Master 11-step E2E test
│   └── .env.example                     # SMTP + JWT config template
│
└── README.md
```

---

## 🤖 AI Stack

| Component | Model | Purpose |
|---|---|---|
| Deepfake Detection | **Xception** (PyTorch) | Binary classification — REAL / DEEPFAKE |
| Face Analysis | **InsightFace (buffalo_l)** | Face count, consistency |
| Content Classification | **Hybrid heuristic classifier** | Sexual content probability |
| Perceptual Hashing | **pHash (imagehash)** | Near-duplicate detection |
| Integrity Verification | **SHA-256** | Hash-gated model loading, media chain of custody |

> **Legal Note:** All AI outputs are labelled "Advisory Evidence Only". SHA-256 hashes are the strongest legal signal.

---

## 🔒 Security Model

- **AI model registry** — models must be SHA-256 verified before loading; hash mismatch → fallback mode
- **OTP gated uploads** — no media accepted without verified email
- **Victim consent gate** — one-time token, takedowns legally blocked without confirmation
- **Secure media streaming** — reviewers stream only; no download headers (`Content-Disposition: inline`)
- **RBAC** — Admin / Reviewer / Victim roles with JWT-based enforcement
- **Immutable timeline** — events are append-only with actor, timestamp, source table logged
- **GDPR-compliant closure** — media physically deleted on case close; forensic hashes preserved

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Next.js 14 (App Router), TypeScript, Tailwind CSS |
| **Backend** | FastAPI (Python), Uvicorn |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **AI / ML** | PyTorch, InsightFace, imagehash |
| **PDF** | fpdf2 |
| **Email** | SMTP (Gmail) |
| **Auth** | JWT (python-jose), passlib (pbkdf2_sha256) |

---

## 🚀 Getting Started

### 1. Backend

```bash
cd server_backend/backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Fill in SMTP_HOST, SMTP_USER, SMTP_PASSWORD, SECRET_KEY

# Start server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 2. Frontend

```bash
# From project root
npm install
npm run dev
# Opens at http://localhost:3000
```

### 3. Activate AI Model

```bash
cd server_backend/backend
python activate_model.py
```

---

## ✅ Production Validation

The system includes a ruthless 11-step end-to-end production validation script:

```bash
cd server_backend/backend
$env:PYTHONIOENCODING='utf-8'   # Windows (for emoji in output)
python verify_production_validation.py
```

| Step | What It Tests |
|---|---|
| 0 | Pre-flight (DEMO_MODE=OFF, 1 active model, clean DB) |
| 1 | OTP send → verify → one-time-use enforcement |
| 2 | Media upload (clean, fake, sexual deepfake, corrupt file) |
| 3 | AI pipeline (SHA-256, pHash, deepfake_probability, risk_level) |
| 4 | Origin intelligence (exact dupe, near-dupe, no false positive) |
| 5 | External OSINT discovery (Telegram, Instagram, adult indexes) |
| 6 | Reviewer flow (create, login, assign, secure stream, decision) |
| 7 | Victim consent (one-time token, CONFIRMED status, timeline) |
| 8 | Legal PDF (AI section + external evidence + timeline) |
| 9 | Takedown automation (prepare + ZIP bundle + SUBMITTED) |
| 10 | Case closure & GDPR media deletion (intel preserved) |
| 11 | Abuse & stress test (10 parallel uploads, misuse blocked) |

**Last run result: ✅ EXIT 0 — ALL 11 STEPS PASSED**

---

## 📄 Environment Variables

```env
# SMTP (required for OTP + reviewer emails)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Disable demo mode in production
DEMO_MODE=0
```

---

## ⚖️ Legal & Ethical

- System does **not** scrape, store PII, or automatically submit to platforms
- All external discovery is **probabilistic and OSINT-only** — no assertions of authorship
- Takedowns require explicit **human-in-the-loop** approval
- All AI results include mandatory **"Advisory Evidence Only"** disclaimers in generated PDFs
- Victim identity is never exposed to reviewers beyond the case email

---

## 👤 Author

**Jagadeesh M** — [jagadeesh28-dev](https://github.com/jagadeesh28-dev)

---

## 📜 License

This project is for educational and research purposes. Not licensed for commercial deployment without legal review.
