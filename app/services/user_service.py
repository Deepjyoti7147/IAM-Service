from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime, timezone

from ..models.user import User, RefreshToken
from ..schemas.user import UserCreate, UserUpdate, UserPasswordUpdate
from ..utils.security import get_password_hash, verify_password
from ..config import settings


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.db.query(User).filter(User.username == username).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return self.db.query(User).filter(User.email == email).first()

    def get_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get list of users with pagination"""
        return self.db.query(User).offset(skip).limit(limit).all()

    def create_user(self, user_data: UserCreate) -> User:
        """Create a new user"""
        hashed_password = get_password_hash(user_data.password)
        
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            hashed_password=hashed_password,
            phone_number=user_data.phone_number,
            department=user_data.department,
            job_title=user_data.job_title
        )
        
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """Update user information"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        update_data = user_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def update_user_password(self, user_id: int, password_data: UserPasswordUpdate) -> bool:
        """Update user password"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        # Verify current password
        if not verify_password(password_data.current_password, user.hashed_password):
            return False

        # Update password
        user.hashed_password = get_password_hash(password_data.new_password)
        self.db.commit()
        return True

    def delete_user(self, user_id: int) -> bool:
        """Delete user"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        self.db.delete(user)
        self.db.commit()
        return True

    def activate_user(self, user_id: int) -> bool:
        """Activate user account"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        user.is_active = True
        self.db.commit()
        return True

    def deactivate_user(self, user_id: int) -> bool:
        """Deactivate user account"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        user.is_active = False
        self.db.commit()
        return True

    def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp"""
        user = self.get_user_by_id(user_id)
        if not user:
            return False

        user.last_login = datetime.now(timezone.utc)
        self.db.commit()
        return True


async def create_admin_user():
    """Create initial admin user if it doesn't exist"""
    from ..database import SessionLocal
    
    db = SessionLocal()
    try:
        user_service = UserService(db)
        
        # Check if admin user already exists
        admin_user = user_service.get_user_by_username(settings.admin_username)
        if admin_user:
            return
        
        # Create admin user
        admin_data = UserCreate(
            username=settings.admin_username,
            email=settings.admin_username,
            password=settings.admin_password,
            full_name=settings.admin_full_name
        )
        
        admin_user = user_service.create_user(admin_data)
        admin_user.is_superuser = True
        admin_user.is_verified = True
        
        db.commit()
        print(f"Admin user created: {settings.admin_username}")
        
    finally:
        db.close()
