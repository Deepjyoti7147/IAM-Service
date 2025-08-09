from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class Permission(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    resource = Column(String(50), nullable=False)  # e.g., "users", "roles", "api_keys"
    action = Column(String(50), nullable=False)    # e.g., "create", "read", "update", "delete"
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships - import moved to avoid circular import
    # roles relationship will be defined after Role model is imported

    def __repr__(self):
        return f"<Permission(id={self.id}, name='{self.name}', resource='{self.resource}', action='{self.action}')>"

    @classmethod
    def create_permission_name(cls, resource: str, action: str) -> str:
        """Create a standardized permission name"""
        return f"{resource}:{action}"
