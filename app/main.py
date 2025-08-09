from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import logging
import time

from .config import settings
from .database import create_tables
from .routers import auth, users, roles, api_keys
from .middleware.auth_middleware import AuthMiddleware
from .services.user_service import create_admin_user
from .utils.logging_config import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan events
    """
    # Startup
    logger.info("Starting up IAM Service...")
    logger.info(f"Configuration: Debug={settings.debug}, Database={settings.database_type}")
    
    try:
        # Create database tables
        create_tables()
        logger.info("Database tables created successfully")
        
        # Create admin user if it doesn't exist
        await create_admin_user()
        logger.info("Admin user verification completed")
        
        logger.info("IAM Service started successfully!")
        
    except Exception as e:
        logger.error(f"Failed to start IAM Service: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down IAM Service...")
    logger.info("IAM Service shutdown completed")


# Create FastAPI application
app = FastAPI(
    title=settings.project_name,
    version=settings.version,
    description="Identity and Access Management Service",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.backend_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom authentication middleware
app.add_middleware(AuthMiddleware)

# Security scheme
security = HTTPBearer()

# Include routers
app.include_router(
    auth.router,
    prefix=f"{settings.api_v1_str}/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix=f"{settings.api_v1_str}/users",
    tags=["Users"]
)

app.include_router(
    roles.router,
    prefix=f"{settings.api_v1_str}/roles",
    tags=["Roles"]
)

app.include_router(
    api_keys.router,
    prefix=f"{settings.api_v1_str}/api-keys",
    tags=["API Keys"]
)


@app.get("/")
async def root():
    """
    Root endpoint
    """
    return {
        "message": "Welcome to IAM Service",
        "version": settings.version,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "service": settings.project_name,
        "version": settings.version
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
