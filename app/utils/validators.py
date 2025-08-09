import re
from typing import Optional
from email_validator import validate_email, EmailNotValidError


def validate_email_address(email: str) -> bool:
    """
    Validate email address format
    """
    try:
        validate_email(email)
        return True
    except EmailNotValidError:
        return False


def validate_username(username: str) -> tuple[bool, Optional[str]]:
    """
    Validate username format and return (is_valid, error_message)
    """
    if not username:
        return False, "Username is required"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    
    if len(username) > 50:
        return False, "Username must not exceed 50 characters"
    
    # Allow letters, numbers, underscores, dots, and hyphens
    if not re.match(r'^[a-zA-Z0-9._-]+$', username):
        return False, "Username can only contain letters, numbers, dots, underscores, and hyphens"
    
    # Must start with a letter or number
    if not re.match(r'^[a-zA-Z0-9]', username):
        return False, "Username must start with a letter or number"
    
    return True, None


def validate_password_strength(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength and return (is_valid, error_message)
    """
    if not password:
        return False, "Password is required"
    
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if len(password) > 128:
        return False, "Password must not exceed 128 characters"
    
    # Check for at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    # Check for at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    # Check for at least one digit
    if not re.search(r'\d', password):
        return False, "Password must contain at least one digit"
    
    # Check for at least one special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, None


def validate_phone_number(phone: str) -> tuple[bool, Optional[str]]:
    """
    Validate phone number format and return (is_valid, error_message)
    """
    if not phone:
        return True, None  # Phone is optional
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Check length (7-15 digits is reasonable for international numbers)
    if len(digits_only) < 7:
        return False, "Phone number must have at least 7 digits"
    
    if len(digits_only) > 15:
        return False, "Phone number must not exceed 15 digits"
    
    return True, None


def validate_role_name(name: str) -> tuple[bool, Optional[str]]:
    """
    Validate role name format and return (is_valid, error_message)
    """
    if not name:
        return False, "Role name is required"
    
    if len(name) < 2:
        return False, "Role name must be at least 2 characters long"
    
    if len(name) > 50:
        return False, "Role name must not exceed 50 characters"
    
    # Allow letters, numbers, spaces, and common punctuation
    if not re.match(r'^[a-zA-Z0-9\s\-_\.]+$', name):
        return False, "Role name can only contain letters, numbers, spaces, hyphens, underscores, and dots"
    
    # Must not start or end with whitespace
    if name != name.strip():
        return False, "Role name cannot start or end with whitespace"
    
    return True, None


def validate_permission_name(name: str) -> tuple[bool, Optional[str]]:
    """
    Validate permission name format and return (is_valid, error_message)
    """
    if not name:
        return False, "Permission name is required"
    
    # Permission names should follow the format: resource:action
    if ':' not in name:
        return False, "Permission name must follow the format 'resource:action'"
    
    parts = name.split(':')
    if len(parts) != 2:
        return False, "Permission name must follow the format 'resource:action'"
    
    resource, action = parts
    
    # Validate resource part
    if not re.match(r'^[a-zA-Z0-9_-]+$', resource):
        return False, "Resource name can only contain letters, numbers, underscores, and hyphens"
    
    # Validate action part
    if not re.match(r'^[a-zA-Z0-9_-]+$', action):
        return False, "Action name can only contain letters, numbers, underscores, and hyphens"
    
    return True, None


def validate_api_key_name(name: str) -> tuple[bool, Optional[str]]:
    """
    Validate API key name format and return (is_valid, error_message)
    """
    if not name:
        return False, "API key name is required"
    
    if len(name) < 2:
        return False, "API key name must be at least 2 characters long"
    
    if len(name) > 100:
        return False, "API key name must not exceed 100 characters"
    
    # Allow letters, numbers, spaces, and common punctuation
    if not re.match(r'^[a-zA-Z0-9\s\-_\.]+$', name):
        return False, "API key name can only contain letters, numbers, spaces, hyphens, underscores, and dots"
    
    # Must not start or end with whitespace
    if name != name.strip():
        return False, "API key name cannot start or end with whitespace"
    
    return True, None


def sanitize_input(text: str, max_length: int = 255) -> str:
    """
    Sanitize user input by removing dangerous characters and limiting length
    """
    if not text:
        return ""
    
    # Remove null bytes and control characters
    sanitized = ''.join(char for char in text if ord(char) >= 32 or char in '\t\n\r')
    
    # Limit length
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    # Strip leading/trailing whitespace
    return sanitized.strip()
