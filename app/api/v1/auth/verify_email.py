from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

from app.schemas.response import SuccessResponse

router = APIRouter()


class VerifyEmailRequest(BaseModel):
    email: EmailStr
    otp: str


@router.post("/verify-email", response_model=SuccessResponse)
def verify_email(payload: VerifyEmailRequest):
    # TODO: implement OTP verification logic
    return SuccessResponse(message="Email verified successfully")
