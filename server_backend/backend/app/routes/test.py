from fastapi import APIRouter, HTTPException

router = APIRouter()

@router.get("/admin")
def test_admin():
    # TODO: Add proper admin authentication check
    return {"message": "Admin auth OK"}

@router.get("/otp")
def test_otp():
    return {"message": "OTP system OK"}