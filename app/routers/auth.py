from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import Any
import logging

from ..database import get_db
from ..schemas.auth import Token, LoginRequest, RefreshTokenRequest, LoginResponse
from ..schemas.user import UserCreate, User
from ..services.auth_service import AuthService
from ..services.user_service import UserService

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")
logger = logging.getLogger("app.routers.auth")


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    request: Request,
    db: Session = Depends(get_db)
) -> Any:
    """
    Register a new user
    """
    client_ip = request.client.host
    logger.info(f"User registration attempt: {user_data.username} from IP: {client_ip}")
    
    user_service = UserService(db)
    
    # Check if user already exists
    if user_service.get_user_by_username(user_data.username):
        logger.warning(f"Registration failed - username already exists: {user_data.username} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    if user_service.get_user_by_email(user_data.email):
        logger.warning(f"Registration failed - email already exists: {user_data.email} from IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    try:
        # Create user
        user = user_service.create_user(user_data)
        logger.info(f"User registered successfully: {user.username} (ID: {user.id}) from IP: {client_ip}")
        
        # Log user creation for audit
        logger.info(f"User registered: {user.username} ({user.email})")
        
        return user
        
    except Exception as e:
        logger.error(f"User registration failed for {user_data.username}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed"
        )


@router.post("/login", response_model=LoginResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    request: Request = None,
    db: Session = Depends(get_db)
) -> Any:
    """
    User login
    """
    client_ip = request.client.host if request else "unknown"
    username = form_data.username
    
    logger.info(f"Login attempt for user: {username} from IP: {client_ip}")
    
    auth_service = AuthService(db)
    
    try:
        # Authenticate user
        user = auth_service.authenticate_user(username, form_data.password)
        if not user:
            logger.warning(f"Login failed for user: {username} from IP: {client_ip} - Invalid credentials")
            logger.warning(f"Invalid credentials for user: {username} from {client_ip}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create tokens
        tokens = auth_service.create_user_tokens(user)
        
        logger.info(f"Login successful for user: {username} (ID: {user.id}) from IP: {client_ip}")
        logger.info(f"Login successful for user: {username} from {client_ip}")
        
        return LoginResponse(
            **tokens,
            user={
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "full_name": user.full_name,
                "is_active": user.is_active,
                "roles": []  # Will implement role loading later
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error for user: {username} from IP: {client_ip} - {e}")
        logger.error(f"Login error for user: {username} from {client_ip} - {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Any:
    """
    Refresh access token
    """
    auth_service = AuthService(db)
    
    try:
        tokens = auth_service.refresh_access_token(refresh_data.refresh_token)
        return tokens
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )


@router.post("/logout")
async def logout(
    refresh_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Any:
    """
    User logout (revoke refresh token)
    """
    auth_service = AuthService(db)
    
    try:
        auth_service.revoke_refresh_token(refresh_data.refresh_token)
        return {"message": "Successfully logged out"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/me", response_model=User)
async def get_current_user_profile(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Any:
    """
    Get current user profile
    """
    auth_service = AuthService(db)
    current_user = auth_service.get_current_user(token, db)
    return current_user
