# app/services/otp_service.py
from twilio.rest import Client
from ap_my_profile.config import TwilioSettings
import random

# Initialize Twilio settings
twilio_settings = TwilioSettings()
client = Client(twilio_settings.TWILIO_SID, twilio_settings.TWILIO_AUTH_TOKEN)

# Temporary storage for OTPs (use Redis in production)
otp_storage = {}


async def send_otp(phone_number: str):
    """Generate and send OTP to phone number"""
    try:
        # Generate 6-digit OTP
        otp = str(random.randint(100000, 999999))
        
        # Store OTP (expires in 5 minutes - implement expiry logic)
        otp_storage[phone_number] = otp
        
        # Send via Twilio
        message = client.messages.create(
            body=f"Your OTP is: {otp}. Valid for 5 minutes.",
            from_=twilio_settings.TWILIO_PHONE_NUMBER,
            to=phone_number
        )
        
        return {
            "success": True,
            "message": "OTP sent successfully",
            "message_sid": message.sid
        }
    except Exception as e:
        return {
            "success": False,
            "message": f"Failed to send OTP: {str(e)}"
        }


async def verify_otp(phone_number: str, otp: str):
    """Verify OTP for phone number"""
    stored_otp = otp_storage.get(phone_number)
    
    if not stored_otp:
        return {
            "success": False,
            "message": "No OTP found for this number"
        }
    
    if stored_otp == otp:
        # Remove OTP after successful verification
        del otp_storage[phone_number]
        return {
            "success": True,
            "message": "OTP verified successfully"
        }
    else:
        return {
            "success": False,
            "message": "Invalid OTP"
        }
