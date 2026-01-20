
from fastapi import APIRouter, Depends, HTTPException, status
from datetime import timedelta
from ap_my_profile.schemas import GoogleLoginRequest, TokenResponse, UserResponse  # Add these to schemas.py
from ap_my_profile.auth.google import verify_google_token
from ap_my_profile.auth.jwt import create_access_token, create_refresh_token
from ap_my_profile.auth.dependencies import get_current_user
from ap_my_profile.config import settings
from ap_my_profile.database import get_user_by_email, create_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/google", response_model=TokenResponse)
async def google_login(login_data: GoogleLoginRequest):
    """
    Google OAuth login endpoint
    """
    # Google token verify karo
    user_info = verify_google_token(login_data.token)
    
    # Database mein user check karo
    user = await get_user_by_email(user_info['email'])
    
    if not user:
        # Naya user create karo
        user = await create_user(user_info)
    
    # JWT tokens generate karo
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user['email'], "name": user['name']},
        expires_delta=access_token_expires
    )
    
    refresh_token = create_refresh_token(
        data={"sub": user['email']}
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserResponse(**user)
    )

@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user = Depends(get_current_user)):
    """Get current user profile"""
    return UserResponse(**current_user)

@router.post("/logout")
async def logout(current_user = Depends(get_current_user)):
    """Logout user"""
    return {"message": f"User {current_user['email']} logged out"}
