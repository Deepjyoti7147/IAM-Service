from jose import JWTError, jwt
from datetime import datetime, timedelta, timezone
from typing import Union, Dict, Any
from ..config import settings


def create_token(data: dict, expires_delta: Union[timedelta, None] = None) -> str:
    """
    Create a JWT token
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def decode_token(token: str) -> Union[Dict[str, Any], None]:
    """
    Decode and verify a JWT token
    """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


def create_access_token(user_id: int, username: str, permissions: list = None) -> str:
    """
    Create an access token for a user
    """
    data = {
        "sub": str(user_id),
        "username": username,
        "permissions": permissions or [],
        "type": "access"
    }
    return create_token(data)


def create_refresh_token(user_id: int, username: str) -> str:
    """
    Create a refresh token for a user
    """
    data = {
        "sub": str(user_id),
        "username": username,
        "type": "refresh"
    }
    expire_delta = timedelta(days=settings.refresh_token_expire_days)
    return create_token(data, expire_delta)


def verify_access_token(token: str) -> Union[Dict[str, Any], None]:
    """
    Verify an access token and return payload if valid
    """
    payload = decode_token(token)
    if payload and payload.get("type") == "access":
        return payload
    return None


def verify_refresh_token(token: str) -> Union[Dict[str, Any], None]:
    """
    Verify a refresh token and return payload if valid
    """
    payload = decode_token(token)
    if payload and payload.get("type") == "refresh":
        return payload
    return None


def get_token_expiry(token: str) -> Union[datetime, None]:
    """
    Get the expiry time of a token
    """
    payload = decode_token(token)
    if payload and "exp" in payload:
        return datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
    return None


def is_token_expired(token: str) -> bool:
    """
    Check if a token is expired
    """
    expiry = get_token_expiry(token)
    if expiry:
        return datetime.now(timezone.utc) > expiry
    return True
