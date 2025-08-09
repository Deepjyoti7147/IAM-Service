from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional, Dict, Any
from datetime import datetime, timedelta, timezone

from ..models.user import User, RefreshToken
from ..schemas.auth import Token
from ..utils.security import verify_password, generate_refresh_token
from ..utils.jwt_handler import (
    create_access_token, 
    create_refresh_token, 
    verify_access_token, 
    verify_refresh_token
)
from ..database import get_db
from .user_service import UserService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


class AuthService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)

    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user with username/email and password"""
        # Try to find user by username or email
        user = self.user_service.get_user_by_username(username)
        if not user:
            user = self.user_service.get_user_by_email(username)
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        # Update last login
        self.user_service.update_last_login(user.id)
        
        return user

    def create_user_tokens(self, user: User) -> Dict[str, Any]:
        """Create access and refresh tokens for user"""
        # Get user permissions
        permissions = user.permissions
        
        # Create access token
        access_token = create_access_token(
            user_id=user.id,
            username=user.username,
            permissions=permissions
        )
        
        # Create refresh token
        refresh_token = create_refresh_token(
            user_id=user.id,
            username=user.username
        )
        
        # Store refresh token in database
        self._store_refresh_token(user.id, refresh_token)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 30 * 60  # 30 minutes in seconds
        }

    def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """Create new access token using refresh token"""
        # Verify refresh token
        payload = verify_refresh_token(refresh_token)
        if not payload:
            raise ValueError("Invalid refresh token")
        
        # Check if refresh token exists in database and is not revoked
        db_token = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token,
            RefreshToken.is_revoked == False
        ).first()
        
        if not db_token:
            raise ValueError("Refresh token not found or revoked")
        
        # Check if token is expired
        if datetime.now(timezone.utc) > db_token.expires_at:
            raise ValueError("Refresh token expired")
        
        # Get user
        user_id = int(payload["sub"])
        user = self.user_service.get_user_by_id(user_id)
        if not user or not user.is_active:
            raise ValueError("User not found or inactive")
        
        # Create new access token
        permissions = user.permissions
        access_token = create_access_token(
            user_id=user.id,
            username=user.username,
            permissions=permissions
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,  # Return same refresh token
            "token_type": "bearer",
            "expires_in": 30 * 60  # 30 minutes in seconds
        }

    def revoke_refresh_token(self, refresh_token: str) -> bool:
        """Revoke a refresh token"""
        db_token = self.db.query(RefreshToken).filter(
            RefreshToken.token == refresh_token
        ).first()
        
        if not db_token:
            raise ValueError("Refresh token not found")
        
        db_token.is_revoked = True
        self.db.commit()
        return True

    def get_current_user(self, token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
        """Get current user from access token"""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
        # Verify access token
        payload = verify_access_token(token)
        if not payload:
            raise credentials_exception
        
        # Get user ID from token
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        
        # Get user from database
        user_service = UserService(db)
        user = user_service.get_user_by_id(int(user_id))
        if user is None:
            raise credentials_exception
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user"
            )
        
        return user

    def _store_refresh_token(self, user_id: int, token: str) -> RefreshToken:
        """Store refresh token in database"""
        expires_at = datetime.now(timezone.utc) + timedelta(days=7)  # 7 days
        
        db_token = RefreshToken(
            token=token,
            user_id=user_id,
            expires_at=expires_at
        )
        
        self.db.add(db_token)
        self.db.commit()
        self.db.refresh(db_token)
        
        return db_token

    def cleanup_expired_tokens(self) -> int:
        """Clean up expired refresh tokens"""
        now = datetime.now(timezone.utc)
        expired_tokens = self.db.query(RefreshToken).filter(
            RefreshToken.expires_at < now
        ).all()
        
        count = len(expired_tokens)
        for token in expired_tokens:
            self.db.delete(token)
        
        self.db.commit()
        return count
