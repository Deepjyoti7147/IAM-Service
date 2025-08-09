from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    is_system_role = Column(Integer, default=0)  # 0=custom, 1=system role
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def __repr__(self):
        return f"<Role(id={self.id}, name='{self.name}')>"

    def add_permission(self, permission):
        """Add a permission to this role"""
        # Will implement later with proper relationships
        pass

    def remove_permission(self, permission):
        """Remove a permission from this role"""
        # Will implement later with proper relationships
        pass

    def has_permission(self, permission_name: str) -> bool:
        """Check if role has a specific permission"""
        # Will implement later with proper relationships
        return False
