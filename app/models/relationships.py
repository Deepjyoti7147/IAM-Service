from sqlalchemy.orm import relationship
from .user import User, user_roles
from .role import Role, role_permissions
from .permission import Permission
from .api_key import APIKey

# Configure relationships after all models are imported to avoid circular imports

# User-Role relationship
User.roles = relationship("Role", secondary=user_roles, back_populates="users")

# Role-User relationship  
Role.users = relationship("User", secondary=user_roles, back_populates="roles")

# Role-Permission relationship
Role.permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")

# Permission-Role relationship
Permission.roles = relationship("Role", secondary=role_permissions, back_populates="permissions")
