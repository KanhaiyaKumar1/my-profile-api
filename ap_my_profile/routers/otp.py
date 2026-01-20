from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ap_my_profile.schemas import SendOTPRequest, VerifyOTPRequest  # Fixed: removed duplicate
from ap_my_profile.services.otp_service import send_otp, verify_otp

otp_storage = {}

router = APIRouter(prefix="/otp", tags=["OTP"])


@router.post("/send")
async def send_otp_endpoint(request: SendOTPRequest):
    try:
        result = await send_otp(request.phone_number)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/verify")
async def verify_otp_endpoint(request: VerifyOTPRequest):
    result = await verify_otp(request.phone_number, request.otp)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@router.post("/resend")  # Fixed: changed @app to @router
async def resend_otp(request: SendOTPRequest):
    """OTP dubara send karta hai"""
    if request.phone_number in otp_storage:
        del otp_storage[request.phone_number]
    
    return await send_otp(request.phone_number)  # Fixed: pass phone_number

@router.get("/")  # Fixed: changed @app to @router
async def root():
    return {
        "message": "Twilio OTP Service",
        "endpoints": {
            "send_otp": "POST /otp/send",
            "verify_otp": "POST /otp/verify",
            "resend_otp": "POST /otp/resend"
        }
    }
