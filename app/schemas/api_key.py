from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime


class APIKeyBase(BaseModel):
    name: str
    permissions: Optional[str] = None
    expires_at: Optional[datetime] = None


class APIKeyCreate(APIKeyBase):
    pass


class APIKeyUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    permissions: Optional[str] = None
    expires_at: Optional[datetime] = None


class APIKeyInDB(APIKeyBase):
    id: int
    key_id: str
    user_id: int
    is_active: bool
    last_used: Optional[datetime] = None
    usage_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class APIKey(APIKeyInDB):
    is_expired: bool
    is_valid: bool


class APIKeyResponse(APIKey):
    """Response schema that includes the actual secret key (only returned on creation)"""
    secret_key: Optional[str] = None


class APIKeyList(BaseModel):
    api_keys: List[APIKey]
    total: int
    page: int
    per_page: int
    pages: int
