from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, otp, admin, reviewer
from app.routes.upload import router as upload_router
from app.db import engine
from app.models import Base
import smtplib
import logging

logger = logging.getLogger(__name__)

app = FastAPI(title="Deepfake Shield API")

# ✅ CORS (required for frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create database tables
Base.metadata.create_all(bind=engine)

# ✅ REGISTER ROUTES with /api prefix
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(otp.router, tags=["OTP"])  # OTP router already has /api/otp prefix
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
from app.routes.admin_additions import router as admin_additions_router
app.include_router(admin_additions_router, prefix="/api/admin", tags=["AdminExtra"])
app.include_router(reviewer.router, prefix="/api/reviewer", tags=["Reviewer"])
from app.routes.takedowns import router as takedowns_router
app.include_router(takedowns_router, prefix="/api/takedowns", tags=["Takedowns"])
app.include_router(upload_router, prefix="/api")
from app.routes.victim import router as victim_router
app.include_router(victim_router, prefix="/api/victim", tags=["Victim"])

@app.get("/")
def root():
    return {"status": "Backend running"}

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.on_event("startup")
def validate_smtp():
    """Validate SMTP connectivity at startup. Non-fatal — server boots regardless."""
    from app.config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD
    if not SMTP_HOST or not SMTP_USER or not SMTP_PASSWORD:
        logger.warning("SMTP not configured (missing .env values). Email delivery will fail.")
        return
    try:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=5)
        server.starttls()
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.quit()
        logger.info("[OK] SMTP validated at startup -- %s:%s", SMTP_HOST, SMTP_PORT)
        print(f"[SMTP OK] SMTP validated at startup ({SMTP_HOST}:{SMTP_PORT})")
    except Exception as e:
        logger.error("[FAIL] SMTP validation failed at startup: %s", e)
        print(f"[SMTP FAIL] SMTP validation failed: {e}")
