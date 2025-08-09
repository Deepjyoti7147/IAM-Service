from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class APIKey(Base):
    __tablename__ = "api_keys"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # Human-readable name for the API key
    key_id = Column(String(50), unique=True, index=True, nullable=False)  # Public identifier
    key_hash = Column(String(255), nullable=False)  # Hashed secret key
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Key properties
    is_active = Column(Boolean, default=True)
    permissions = Column(Text, nullable=True)  # JSON string of permissions (optional scope limitation)
    
    # Usage tracking
    last_used = Column(DateTime(timezone=True), nullable=True)
    usage_count = Column(Integer, default=0)
    
    # Expiration
    expires_at = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationship
    user = relationship("User", back_populates="api_keys")

    def __repr__(self):
        return f"<APIKey(id={self.id}, name='{self.name}', key_id='{self.key_id}', user_id={self.user_id})>"

    @property
    def is_expired(self) -> bool:
        """Check if the API key is expired"""
        if self.expires_at is None:
            return False
        from datetime import datetime, timezone
        return datetime.now(timezone.utc) > self.expires_at

    @property
    def is_valid(self) -> bool:
        """Check if the API key is valid (active and not expired)"""
        return self.is_active and not self.is_expired

    def increment_usage(self):
        """Increment usage count and update last used timestamp"""
        self.usage_count += 1
        from datetime import datetime, timezone
        self.last_used = datetime.now(timezone.utc)
