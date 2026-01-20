# CREATE THIS FILE - GOOGLE OAUTH FUNCTIONS

from google.oauth2 import id_token
from google.auth.transport import requests
from fastapi import HTTPException, status
from ap_my_profile.config import settings

def verify_google_token(token: str) -> dict:
    """
    Google OAuth token verify karo
    
    Args:
        token: Google se mila JWT token
    
    Returns:
        User information dict
    """
    try:
        # Google token verify karo
        idinfo = id_token.verify_oauth2_token(
            token, 
            requests.Request(), 
            settings.GOOGLE_CLIENT_ID
        )
        
        # Email verified check karo
        if not idinfo.get('email_verified', False):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email not verified by Google"
            )
        
        # User info extract karo
        user_info = {
            "google_id": idinfo['sub'],
            "email": idinfo['email'],
            "name": idinfo.get('name', ''),
            "picture": idinfo.get('picture', ''),
            "email_verified": idinfo.get('email_verified', False)
        }
        
        return user_info
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid Google token: {str(e)}"
        )
