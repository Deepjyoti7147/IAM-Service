import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from cassandra.cqlengine import columns
from cassandra.cqlengine.models import Model


class CassandraUser(Model):
    """Cassandra User model for high-scale IAM"""
    __table_name__ = 'users'
    
    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    username = columns.Text(required=True)
    email = columns.Text(required=True)
    full_name = columns.Text(required=True)
    hashed_password = columns.Text(required=True)
    is_active = columns.Boolean(default=True)
    is_superuser = columns.Boolean(default=False)
    is_verified = columns.Boolean(default=False)
    mfa_enabled = columns.Boolean(default=False)
    mfa_secret = columns.Text()
    phone_number = columns.Text()
    department = columns.Text()
    job_title = columns.Text()
    created_at = columns.DateTime(default=datetime.now)
    updated_at = columns.DateTime()
    last_login = columns.DateTime()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'id': str(self.id),
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'is_active': self.is_active,
            'is_superuser': self.is_superuser,
            'is_verified': self.is_verified,
            'mfa_enabled': self.mfa_enabled,
            'phone_number': self.phone_number,
            'department': self.department,
            'job_title': self.job_title,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
        }


class CassandraUserByUsername(Model):
    """Index table for username lookups"""
    __table_name__ = 'users_by_username'
    
    username = columns.Text(primary_key=True)
    user_id = columns.UUID(required=True)
    email = columns.Text(required=True)
    created_at = columns.DateTime(default=datetime.now)


class CassandraUserByEmail(Model):
    """Index table for email lookups"""
    __table_name__ = 'users_by_email'
    
    email = columns.Text(primary_key=True)
    user_id = columns.UUID(required=True)
    username = columns.Text(required=True)
    created_at = columns.DateTime(default=datetime.now)


class CassandraRefreshToken(Model):
    """Refresh tokens for JWT authentication"""
    __table_name__ = 'refresh_tokens'
    
    token = columns.Text(primary_key=True)
    user_id = columns.UUID(required=True)
    expires_at = columns.DateTime(required=True)
    is_revoked = columns.Boolean(default=False)
    created_at = columns.DateTime(default=datetime.now)


class CassandraUserSession(Model):
    """User session tracking"""
    __table_name__ = 'user_sessions'
    
    user_id = columns.UUID(primary_key=True)
    session_id = columns.Text(primary_key=True, clustering_order="DESC")
    ip_address = columns.Text()
    user_agent = columns.Text()
    created_at = columns.DateTime(default=datetime.now)
    last_activity = columns.DateTime(default=datetime.now)
    is_active = columns.Boolean(default=True)


class CassandraAPIKey(Model):
    """API Keys for service authentication"""
    __table_name__ = 'api_keys'
    
    key_id = columns.Text(primary_key=True)
    user_id = columns.UUID(required=True)
    name = columns.Text(required=True)
    key_hash = columns.Text(required=True)
    is_active = columns.Boolean(default=True)
    permissions = columns.Text()  # JSON string
    last_used = columns.DateTime()
    usage_count = columns.Counter()
    expires_at = columns.DateTime()
    created_at = columns.DateTime(default=datetime.now)
    updated_at = columns.DateTime()


class CassandraRole(Model):
    """Roles for RBAC"""
    __table_name__ = 'roles'
    
    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    name = columns.Text(required=True)
    description = columns.Text()
    is_system_role = columns.Boolean(default=False)
    created_at = columns.DateTime(default=datetime.now)
    updated_at = columns.DateTime()


class CassandraUserRole(Model):
    """User-Role mapping"""
    __table_name__ = 'user_roles'
    
    user_id = columns.UUID(primary_key=True)
    role_id = columns.UUID(primary_key=True)
    role_name = columns.Text(required=True)
    assigned_at = columns.DateTime(default=datetime.now)
    assigned_by = columns.UUID()


class CassandraPermission(Model):
    """Permissions for fine-grained access control"""
    __table_name__ = 'permissions'
    
    id = columns.UUID(primary_key=True, default=uuid.uuid4)
    name = columns.Text(required=True)
    description = columns.Text()
    resource = columns.Text(required=True)
    action = columns.Text(required=True)
    created_at = columns.DateTime(default=datetime.now)
    updated_at = columns.DateTime()
