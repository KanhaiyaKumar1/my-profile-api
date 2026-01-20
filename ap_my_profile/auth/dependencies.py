from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from ap_my_profile.auth.jwt import verify_token
from ap_my_profile.database import get_user_by_email  # Your existing database function

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/google")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Current logged-in user ko fetch karo
    Protected routes mein use karo
    """
    # Token verify karo
    email = verify_token(token)
    
    # Database se user fetch karo
    user = await get_user_by_email(email)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user
