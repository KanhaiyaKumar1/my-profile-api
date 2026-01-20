from datetime import datetime, timedelta
from multiprocessing import get_context
from bson.objectid import ObjectId
from fastapi import APIRouter, Response, status, Depends, HTTPException, Request
from jose import jwt
import base64

from ap_my_profile.auth import oauth2

from ..db_async import get_database
from ap_my_profile.models.OTP import OTPModel

from ..database import User
from ap_my_profile.serializers.userSerializers import userEntity, userResponseEntity
from .. import schemas, utils
from ap_my_profile import notification
from ..config import settings
from ap_my_profile.notification import NotificationService


router = APIRouter()
router = APIRouter(prefix="/api/auth", tags=["Authentication"])

notification = NotificationService()
ACCESS_TOKEN_EXPIRES_IN = settings.ACCESS_TOKEN_EXPIRES_IN
REFRESH_TOKEN_EXPIRES_IN = settings.REFRESH_TOKEN_EXPIRES_IN


def create_access_token(user_id: str) -> str:
    """Create JWT access token"""
    private_key = base64.b64decode(settings.JWT_PRIVATE_KEY).decode("utf-8")

    payload = {
        "sub": str(user_id),
        "exp": datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRES_IN),
        "iat": datetime.now(),
        "type": "access",
    }

    return jwt.encode(payload, private_key, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user_id: str) -> str:
    """Create JWT refresh token"""
    private_key = base64.b64decode(settings.JWT_PRIVATE_KEY).decode("utf-8")

    payload = {
        "sub": str(user_id),
        "exp": datetime.now() + timedelta(minutes=REFRESH_TOKEN_EXPIRES_IN),
        "iat": datetime.now(),
        "type": "refresh",
    }

    return jwt.encode(payload, private_key, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    """Decode and verify JWT token"""
    try:
        public_key = base64.b64decode(settings.JWT_PUBLIC_KEY).decode("utf-8")
        payload = jwt.decode(token, public_key, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except Exception:
        return None


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    response_model=schemas.UserResponse,
)
async def create_user(payload: schemas.CreateUserSchema):
    # Check if user already exist
    user = User.find_one({"email": payload.email.lower()})
    if user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Account already exist"
        )

    # Compare password and passwordConfirm
    if payload.password != payload.passwordConfirm:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Passwords do not match"
        )

    # Hash the password
    hashed_password = utils.hash_password(payload.password)

    # Create user dict
    user_data = {
        "name": payload.name,
        "email": payload.email.lower(),
        "password": hashed_password,
        "photo": payload.photo,
        "verified": True,
    }

    # Insert user
    result = User.insert_one(user_data)
    new_user = userResponseEntity(User.find_one({"_id": result.inserted_id}))

    return {"status": "success", "user": new_user}


@router.post("/login")
def login(payload: schemas.LoginUserSchema, response: Response):
    # Check if the user exist
    db_user = User.find_one({"email": payload.email.lower()})
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect Email or Password",
        )
    user = userEntity(db_user)

    # Check if the password is valid
    if not utils.verify_password(payload.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect Email or Password",
        )

    # Create access token
    access_token = create_access_token(user_id=str(user["id"]))

    # Create refresh token
    refresh_token = create_refresh_token(user_id=str(user["id"]))

    # Store refresh and access tokens in cookie
    response.set_cookie(
        "access_token",
        access_token,
        max_age=ACCESS_TOKEN_EXPIRES_IN * 60,
        expires=ACCESS_TOKEN_EXPIRES_IN * 60,
        path="/",
        domain=None,
        secure=False,
        httponly=True,
        samesite="lax",
    )
    response.set_cookie(
        "refresh_token",
        refresh_token,
        max_age=REFRESH_TOKEN_EXPIRES_IN * 60,
        expires=REFRESH_TOKEN_EXPIRES_IN * 60,
        path="/",
        domain=None,
        secure=False,
        httponly=True,
        samesite="lax",
    )
    response.set_cookie(
        "logged_in",
        "True",
        max_age=ACCESS_TOKEN_EXPIRES_IN * 60,
        expires=ACCESS_TOKEN_EXPIRES_IN * 60,
        path="/",
        domain=None,
        secure=False,
        httponly=False,
        samesite="lax",
    )

    # Send both access
    return {"status": "success", "access_token": access_token}


@router.get("/refresh")
def refresh_token(response: Response, request: Request):
    try:
        # Get refresh token from cookie
        refresh_token = request.cookies.get("refresh_token")
        if not refresh_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Please provide refresh token",
            )

        # Decode refresh token
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )

        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not refresh access token",
            )

        user = userEntity(User.find_one({"_id": ObjectId(str(user_id))}))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="The user belonging to this token no longer exist",
            )

        # Create new access token
        access_token = create_access_token(user_id=str(user["id"]))

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    response.set_cookie(
        "access_token",
        access_token,
        max_age=ACCESS_TOKEN_EXPIRES_IN * 60,
        expires=ACCESS_TOKEN_EXPIRES_IN * 60,
        path="/",
        domain=None,
        secure=False,
        httponly=True,
        samesite="lax",
    )
    response.set_cookie(
        "logged_in",
        "True",
        max_age=ACCESS_TOKEN_EXPIRES_IN * 60,
        expires=ACCESS_TOKEN_EXPIRES_IN * 60,
        path="/",
        domain=None,
        secure=False,
        httponly=False,
        samesite="lax",
    )
    return {"access_token": access_token}


@router.get("/logout", status_code=status.HTTP_200_OK)
def logout(response: Response, user_id: str = Depends(oauth2.require_user)):
    # Clear cookies
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    response.delete_cookie("logged_in")

    return {"status": "success"}


@router.post("/send-test-email")
async def send_test_email():
    await notification.send_email(
        recipients=["kanhaiyahp11@gmail.com"],
        subject="Test Email",
        body="Hello , email is working properly 🚀",
    )
    return {"message": "Email sent successfully"}


@router.post("/password-reset/request", response_model=schemas.OTPResponse)
async def request_password_reset(
    request: schemas.PasswordResetRequest, db=Depends(get_database)
):
    """Request password reset - sends OTP to email"""

    # Check if user exists
    user = await db.users.find_one({"email": request.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email does not exist",
        )

    # Generate OTP
    otp_code = utils.generate_otp()

    # Delete old OTPs for this email
    await db.otps.delete_many({"email": request.email})

    # Save OTP to database
    otp_data = OTPModel(
        email=request.email,
        otp_code=otp_code,
        expires_at=utils.get_otp_expiry_time(minutes=1),
    )

    await db.otps.insert_one(otp_data.model_dump())

    # Send OTP via email
    try:
        notification_service = NotificationService()
        await notification_service.send_otp_email(request.email, otp_code)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send email: {str(e)}",
        )

    return schemas.OTPResponse(
        message="OTP sent successfully to your email", email=request.email
    )


@router.post("/password-reset/verify")
async def verify_otp_and_reset_password(
    request: schemas.PasswordResetVerify, db=Depends(get_database)
):
    """Verify OTP and reset password"""

    # Find OTP
    otp_record = await db.otps.find_one(
        {"email": request.email, "otp_code": request.otp, "is_used": False}
    )

    if not otp_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid OTP"
        )

    # Check if OTP is expired
    if utils.is_otp_expired(otp_record["expires_at"]):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP has expired. Please request a new one.",
        )

    # Find user
    user = await db.users.find_one({"email": request.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Update password
    hashed_password = utils.hash_password(request.new_password)
    await db.users.update_one(
        {"email": request.email}, {"$set": {"password": hashed_password}}
    )

    # Mark OTP as used
    await db.otps.update_one(
        {"email": request.email, "otp_code": request.otp}, {"$set": {"is_used": True}}
    )

    return {"message": "Password reset successful", "email": request.email}


@router.post("/password-reset/resend", response_model=schemas.OTPResponse)  # noqa: F821
async def resend_otp(request: schemas.PasswordResetRequest, db=Depends(get_database)):
    """Resend OTP for password reset"""

    # Check if user exists
    user = await db.users.find_one({"email": request.email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email does not exist",
        )

    # Generate new OTP
    otp_code = utils.generate_otp()

    # Delete old OTPs
    await db.otps.delete_many({"email": request.email})

    # Save new OTP
    otp_data = OTPModel(
        email=request.email,
        otp_code=otp_code,
        expires_at=utils.get_otp_expiry_time(minutes=1),
    )

    await db.otps.insert_one(otp_data.model_dump())

    # Send OTP via email
    try:
        await NotificationService.send_otp_email(request.email, otp_code)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send email: {str(e)}",
        )

    return schemas.OTPResponse(message="OTP resent successfully", email=request.email)
