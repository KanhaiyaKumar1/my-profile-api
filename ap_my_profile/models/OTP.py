from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class OTPModel(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "email": "patelkanhaiya.4523@gmail.com",
                "otp_code": "123456",
                "expires_at": "2024-01-20T12:00:00",
                "is_used": False
            }
        }
    )
    
    email: str
    otp_code: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expires_at: datetime
    is_used: bool = False
