# 🛡️ Deepfake Shield — Enterprise Deepfake Detection & Forensic Takedown Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python: 3.14+](https://img.shields.io/badge/Python-3.14+-blue.svg)](https://www.python.org/)
[![Next.js: 16+](https://img.shields.io/badge/Next.js-16+-black.svg)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.10+-ee4c2c.svg)](https://pytorch.org/)

**Deepfake Shield** is an end-to-end, production-ready AI forensic platform and automated legal complaint engine designed to detect synthetic image/video manipulations, track origin intelligence across web platforms, enforce victim consent gating, and auto-generate takedown evidence packages.

---

## 🌟 Executive Key Features

- **🔍 Multi-Modal AI Forensic Engine:**
  - **InsightFace (`buffalo_l`)** 5-point facial landmark alignment & bounding box extraction.
  - **PyTorch Spatial-Frequency Artifact Classifier:** High-frequency Fourier power spectrum analysis, Laplacian noise variance, and YCrCb chrominance discrepancy modeling.
  - **Resolution-Aware Quality Gate:** Automated calibration for heavily compressed or low-resolution social media thumbnails.
- **🌐 Origin Intelligence & Perceptual Hash Indexing:**
  - `pHash` perceptual hashing & Hamming distance matching for duplicate and near-duplicate asset tracking.
  - SHA-256 cryptographic vault hashing.
- **⚖️ Automated Legal Takedown Pipeline:**
  - Automated PDF legal complaint generation (`ReportLab` engine) with embedded SHA-256 hashes, timestamps, and evidence logs.
  - One-click ZIP Takedown Evidence Bundle generation (`takedown_bundle.zip`).
- **🔐 Victim Privacy & Immutable Audit Trail:**
  - One-Time Password (OTP) verification with secure token consent link generation.
  - Chronological event timeline logging (`MediaTimelineEvent`) recording 100% of case lifecycle actions.
- **💻 Enterprise Web Interface:**
  - Next.js 16 modern dashboard with real-time risk scores, reviewer management, and forensic audit breakdown.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Ingestion["1. Ingestion & Origin Intelligence"]
        A["User / Victim Media Upload"] --> B["FastAPI Ingestion Gateway"]
        B --> C["SHA-256 Vault & pHash Perceptual Indexing"]
        B --> D["InsightFace Bounding Box & Landmark Alignment"]
    end

    subgraph Forensics["2. AI Forensic Engine & Quality Gate"]
        D --> E["Spatial-Frequency PyTorch Model Engine"]
        E --> F["Dynamic Risk Scoring Engine (0 - 100)"]
    end

    subgraph Governance["3. Reviewer & Legal Takedown Pipeline"]
        F --> G["RBAC Admin & Reviewer Decision Assignment"]
        G --> H["Victim Consent Token Verification Gate"]
        H --> I["Automated Legal PDF Complaint Generator"]
        I --> J["ZIP Takedown Evidence Package"]
        J --> K["Immutable Media Timeline Audit Trail"]
    end
```

---

## 🛠️ Technology Stack

| Layer | Technologies & Frameworks |
| :--- | :--- |
| **Backend API** | Python 3.14, FastAPI, Uvicorn, SQLAlchemy, Pydantic |
| **AI / Computer Vision** | PyTorch, InsightFace (`buffalo_l`), ONNX Runtime, OpenCV, PIL, NumPy |
| **Frontend UI** | Next.js 16, React 19, TypeScript, Vanilla CSS Design System |
| **Database & Cache** | SQLite / PostgreSQL, SQLAlchemy ORM |
| **Forensics & Legal** | ReportLab PDF Engine, `imagehash` (pHash), Cryptography (SHA-256) |
| **Security & Auth** | JWT (PyJWT), Passlib (PBKDF2), SMTP OTP Mailer |

---

## 📁 Repository Structure

```
.
├── server_backend/backend/     # Backend FastAPI Service & AI Engines
│   ├── app/                    # Production Core Application
│   │   ├── ai/                 # Image & Video Forensic Analyzers
│   │   │   └── models/         # Model Registry & PyTorch Weights
│   │   ├── api/                # FastAPI Endpoints (Upload, Admin, Victim, Takedowns)
│   │   ├── models/             # SQLAlchemy ORM Database Schemas
│   │   ├── services/           # Legal PDF Generator & Mailer Services
│   │   ├── config.py           # Environment Configuration Loader
│   │   └── main.py             # FastAPI App Entry Point
│   ├── tests/                  # Verification Test Infrastructure
│   │   ├── unit/               # Unit Tests (Auth, OTP)
│   │   ├── integration/        # Integration Suites (AI, Origin, Takedowns)
│   │   └── production/         # Production Validation Suites (verify_system_ruthless.py)
│   ├── tools/                  # Reusable MLOps & Forensic Utilities
│   │   ├── validate_ai_forensics.py    # Real vs Deepfake Forensic Audit Suite
│   │   ├── investigate_false_positives.py # 11-Stage Quality Gate & CAM Analyzer
│   │   ├── import_smdd_dataset.py     # SMDD Synthetic Dataset Importer
│   │   └── benchmark_model.py         # AI Model Benchmarking Utility
│   ├── docs/                   # System Documentation & Specifications
│   ├── reports/latest/         # Execution Reports & Metric Logs
│   ├── uploads/                # User Upload Storage (.gitignore protected)
│   ├── complaints/             # Generated PDF Complaints (.gitignore protected)
│   ├── evidence/               # ZIP Takedown Packages (.gitignore protected)
│   └── logs/                   # Application Runtime Logs (.gitignore protected)
├── src/                        # Next.js 16 Web Application Frontend
│   ├── app/                    # Next.js App Router Pages (Dashboard, Reviewer, Admin)
│   └── components/             # Reusable UI Components
├── repository_audit.md         # Full Repository Inventory & Classification
└── README.md                   # System Documentation
```

---

## 🚀 Quick Start Guide

### Prerequisites
- **Python:** 3.10+ (Recommended: 3.14)
- **Node.js:** 18+
- **CUDA:** 12.6+ (Optional, for GPU acceleration)

---

### 1. Environment Configuration

Copy the example environment template into `server_backend/backend/.env`:

```bash
cp server_backend/backend/.env.example server_backend/backend/.env
```

Edit `server_backend/backend/.env`:

```env
# SMTP Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# JWT Security
SECRET_KEY=super-secret-random-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Demo Mode (1 skips real SMTP email sending for local development)
DEMO_MODE=1
```

---

### 2. Backend Setup & Startup

```bash
# Navigate to backend directory
cd server_backend/backend

# Install Python dependencies
pip install -r requirements.txt

# Start FastAPI Uvicorn Server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API documentation will be available at `http://localhost:8000/docs`.

---

### 3. Frontend Setup & Startup

```bash
# In project root
npm install

# Start Next.js Development Server
npm run dev
```

Open `http://localhost:3000` in your browser.

---

## 🧪 Production Verification & Forensic Benchmarking

To verify the platform's integrity or audit AI performance on custom datasets:

```bash
# Run 25-Stage Production Integrity Audit
python server_backend/backend/tests/production/verify_system_ruthless.py

# Run AI Class Separation Forensic Audit (Real vs. Deepfake)
python server_backend/backend/tools/validate_ai_forensics.py

# Run 11-Stage False Positive Quality Gate Audit
python server_backend/backend/tools/investigate_false_positives.py
```

---

## 🔒 Security & Privacy Commitments

- **Zero Secret Exposure:** Production credentials, API keys, and environment variables are strictly loaded via `.env` and never committed to version control.
- **Dataset Isolation:** User uploads (`uploads/`), generated legal PDFs (`complaints/`), ZIP evidence packages (`evidence/`), and training datasets are strictly ignored in `.gitignore`.
- **GDPR / Privacy Compliance:** Consent token links enforce victim approval before legal complaint PDFs are finalized.

---

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.
