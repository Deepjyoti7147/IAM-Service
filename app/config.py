from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Database - SQLite (fallback)
    database_url: str = "sqlite:///./iam_service.db"
    test_database_url: str = "sqlite:///./test_iam_service.db"
    
    # Cassandra Configuration
    cassandra_hosts: List[str] = ["127.0.0.1"]
    cassandra_port: int = 9042
    cassandra_keyspace: str = "iam_service"
    cassandra_username: str = ""
    cassandra_password: str = ""
    cassandra_datacenter: str = "datacenter1"
    cassandra_replication_factor: int = 3
    
    # Database Type Selection
    database_type: str = "cassandra"  # "sqlite" or "cassandra"
    
    # Security
    secret_key: str = "your-super-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Application
    debug: bool = True
    api_v1_str: str = "/api/v1"
    project_name: str = "IAM Service"
    version: str = "1.0.0"
    
    # CORS
    backend_cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    # MFA
    mfa_issuer_name: str = "IAM Service"
    mfa_account_name: str = "iam@yourcompany.com"
    
    # Admin User
    admin_username: str = "admin@example.com"
    admin_password: str = "ChangeThis123!"
    admin_full_name: str = "System Administrator"

    model_config = {"env_file": ".env", "case_sensitive": False}


settings = Settings()
