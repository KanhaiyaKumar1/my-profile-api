import base64
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from bson.objectid import ObjectId

from ap_my_profile.serializers.userSerializers import userEntity
from ..database import User
from ..config import settings

# Security scheme for bearer token
security = HTTPBearer()


class NotVerified(Exception):
    pass


class UserNotFound(Exception):
    pass


def decode_jwt(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        public_key = base64.b64decode(settings.JWT_PUBLIC_KEY).decode('utf-8')
        payload = jwt.decode(
            token,
            public_key,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def require_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Dependency to require authenticated user"""
    try:
        token = credentials.credentials
        
        # Decode token
        payload = decode_jwt(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Token is invalid or has expired'
            )
        
        # Get user ID from token
        user_id = payload.get('sub')
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail='Token is invalid or has expired'
            )
        
        # Find user in database
        user = userEntity(User.find_one({'_id': ObjectId(str(user_id))}))
        
        if not user:
            raise UserNotFound('User no longer exist')
        
        if not user.get("verified"):
            raise NotVerified('You are not verified')
        
        return user_id
        
    except UserNotFound:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='User no longer exist'
        )
    except NotVerified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Please verify your account'
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Token is invalid or has expired'
        )
    
