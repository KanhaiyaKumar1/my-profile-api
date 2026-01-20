from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, constr


class UserBaseSchema(BaseModel):
    name: str
    email: str
    photo: str

    class Config:
        from_attributes = True


class CreateUserSchema(BaseModel):
    name: str
    email: str
    photo: str
    password: constr(min_length=8)
    passwordConfirm: str
    verified: bool


class LoginUserSchema(BaseModel):
    email: EmailStr
    password: constr(min_length=8)

class UserResponseSchema(BaseModel):
    id: str
    name: str
    email: str
    photo: str

    class Config:
        from_attributes = True


class UserResponse(BaseModel):
    status: str
    user: UserResponseSchema

class SendEmailSchema(BaseModel):
    email: EmailStr
    subject: str
    body: str


class PasswordResetRequest(BaseModel):
    email: EmailStr

class PasswordResetVerify(BaseModel):
    email: EmailStr
    otp: str
    new_password: str


class OTPResponse(BaseModel):
    message: str
    email: str


class SendOTPRequest(BaseModel):
    phone_number: str

class VerifyOTPRequest(BaseModel):
    phone_number: str
    otp: str


class GoogleLoginRequest(BaseModel):
    token: str  # Google se mila JWT token

class UserResponse(BaseModel):
    id: str
    email: EmailStr
    name: str
    picture: Optional[str] = None
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse    
