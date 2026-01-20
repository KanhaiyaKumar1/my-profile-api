from datetime import datetime, timedelta, timezone
import random
import string
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(password: str, hashed_password: str):
    return pwd_context.verify(password, hashed_password)


def generate_otp(length: int = 6) -> str:
    """Generate a random OTP"""
    return ''.join(random.choices(string.digits, k=length))

def is_otp_expired(expires_at: datetime) -> bool:
    """Check if OTP is expired"""
    return datetime.now(timezone.utc) > expires_at

def get_otp_expiry_time(minutes: int = 1) -> datetime:
    """Get OTP expiry datetime"""
    return datetime.now(timezone.utc) + timedelta(minutes=minutes)
