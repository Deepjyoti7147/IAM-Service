from passlib.context import CryptContext
from passlib.hash import bcrypt
from fastapi.security import OAuth2PasswordBearer
import secrets
import string
from typing import Union, Any
from datetime import datetime, timedelta, timezone

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt
    """
    return pwd_context.hash(password)


def generate_random_string(length: int = 32, include_symbols: bool = False) -> str:
    """
    Generate a random string of specified length
    """
    characters = string.ascii_letters + string.digits
    if include_symbols:
        characters += string.punctuation
    
    return ''.join(secrets.choice(characters) for _ in range(length))


def generate_api_key_id() -> str:
    """
    Generate a unique API key ID (public identifier)
    """
    return f"iam_{''.join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(20))}"


def generate_api_secret() -> str:
    """
    Generate a secure API secret key
    """
    return secrets.token_urlsafe(32)


def generate_refresh_token() -> str:
    """
    Generate a secure refresh token
    """
    return secrets.token_urlsafe(64)


def create_access_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    """
    Create a JWT access token
    """
    from .jwt_handler import create_token
    return create_token(data, expires_delta)


def verify_token(token: str) -> Union[dict, None]:
    """
    Verify and decode a JWT token
    """
    from .jwt_handler import decode_token
    return decode_token(token)


def hash_api_key(api_key: str) -> str:
    """
    Hash an API key for secure storage
    """
    return get_password_hash(api_key)


def verify_api_key(plain_key: str, hashed_key: str) -> bool:
    """
    Verify an API key against its hash
    """
    return verify_password(plain_key, hashed_key)


def is_strong_password(password: str) -> bool:
    """
    Check if a password meets strength requirements
    """
    if len(password) < 8:
        return False
    
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in string.punctuation for c in password)
    
    return has_upper and has_lower and has_digit


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing dangerous characters
    """
    # Remove dangerous characters
    dangerous_chars = '<>:"/\\|?*'
    for char in dangerous_chars:
        filename = filename.replace(char, '_')
    
    # Remove leading/trailing whitespace and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty and not a reserved name
    if not filename or filename.lower() in ['con', 'prn', 'aux', 'nul', 'com1', 'com2', 'com3', 'com4', 'com5', 'com6', 'com7', 'com8', 'com9', 'lpt1', 'lpt2', 'lpt3', 'lpt4', 'lpt5', 'lpt6', 'lpt7', 'lpt8', 'lpt9']:
        filename = 'file'
    
    return filename


def calculate_pagination(page: int, per_page: int, total: int) -> dict:
    """
    Calculate pagination metadata
    """
    pages = (total + per_page - 1) // per_page
    
    return {
        'page': page,
        'per_page': per_page,
        'total': total,
        'pages': pages,
        'has_prev': page > 1,
        'has_next': page < pages,
        'prev_page': page - 1 if page > 1 else None,
        'next_page': page + 1 if page < pages else None
    }
