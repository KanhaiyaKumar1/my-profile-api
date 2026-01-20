
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType

from ap_my_profile.config import NotificationSettings, TwilioSettings


class NotificationService:
    def __init__(self):
        self.fastmail = FastMail(
            ConnectionConfig(
                **NotificationSettings().model_dump(),
            )
        )
    
    async def send_email(
            self,
            recipients: list[str],
            subject: str,
            body: str,
    ):
        message = MessageSchema(
            recipients=recipients,
            subject=subject,
            body=body,
            subtype=MessageType.html,
        )
        await self.fastmail.send_message(message)

    async def send_otp_email(self, email: str, otp: str):  
        """Send OTP email for password reset"""
        subject = "Password Reset OTP"
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif; padding: 20px;">
                <h2>Password Reset Request</h2>
                <p>You have requested to reset your password.</p>
                <p>Your OTP code is:</p>
                <h1 style="color: #4CAF50; letter-spacing: 5px;">{otp}</h1>
                <p>This OTP will expire in 10 minutes.</p>
                <p>If you didn't request this, please ignore this email.</p>
                <br>
                <p>Best regards,<br>Your Company Team</p>
            </body>
        </html>
        """
        await self.send_email(recipients=[email], subject=subject, body=body)


    # def __init__(self):
    #     email_settings = NotificationSettings()
    #     twilio_settings = TwilioSettings()
        
    #     self.conf = ConnectionConfig(**email_settings.model_dump())
        
    #     # Twilio config
    #     self.twilio_sid = twilio_settings.TWILIO_SID
    #     self.twilio_auth_token = twilio_settings.TWILIO_AUTH_TOKEN
    #     self.twilio_phone_number = twilio_settings.TWILIO_PHONE_NUMBER


    
