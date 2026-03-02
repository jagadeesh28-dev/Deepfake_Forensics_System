from fastapi import APIRouter
from pydantic import BaseModel
from app.services.email_service import send_case_email

router = APIRouter()

class EmailRequest(BaseModel):
    email: str
    case_id: str
    case_status: str
    template: str

@router.post("/send-email")
def send_email(data: EmailRequest):
    result = send_case_email(data.dict())

    if result:
        return {"status": "sent"}
    return {"status": "failed"}

