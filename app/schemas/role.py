from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime


class RoleBase(BaseModel):
    name: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    permissions: Optional[List[int]] = []


class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class RoleInDB(RoleBase):
    id: int
    is_system_role: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class Role(RoleInDB):
    permissions: List["PermissionInDB"] = []
    user_count: Optional[int] = None


class RoleList(BaseModel):
    roles: List[Role]
    total: int
    page: int
    per_page: int
    pages: int


class RoleAssignment(BaseModel):
    user_id: int
    role_ids: List[int]


# Import to avoid circular imports
from .permission import PermissionInDB
Role.model_rebuild()
