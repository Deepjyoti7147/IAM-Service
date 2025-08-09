import logging
import logging.handlers
import os
from pathlib import Path
from typing import Dict, Any


class SecurityLogger:
    """Security-focused logger for authentication and authorization events."""
    
    def __init__(self, name: str = "security"):
        self.logger = logging.getLogger(name)
    
    def login_attempt(self, username: str, success: bool, ip_address: str = None):
        """Log login attempts."""
        status = "SUCCESS" if success else "FAILED"
        if success:
            self.logger.info(f"Login {status} for user: {username} from {ip_address or 'unknown'}")
        else:
            self.logger.warning(f"Login {status} for user: {username} from {ip_address or 'unknown'}")
    
    def logout(self, username: str, ip_address: str = None):
        """Log logout events."""
        self.logger.info(f"User logged out: {username} from {ip_address or 'unknown'}")
    
    def permission_denied(self, username: str, resource: str, action: str, ip_address: str = None):
        """Log permission denied events."""
        self.logger.warning(f"Permission denied - User: {username}, Resource: {resource}, Action: {action}")
    
    def token_event(self, username: str, event: str, token_type: str = "access", ip_address: str = None):
        """Log token-related events."""
        self.logger.info(f"Token {event} for user: {username} (type: {token_type})")


class AuditLogger:
    """Audit logger for tracking user actions and data changes."""
    
    def __init__(self, name: str = "audit"):
        self.logger = logging.getLogger(name)
    
    def user_action(self, user_id: str, action: str, resource: str, details: Dict[str, Any] = None):
        """Log user actions."""
        self.logger.info(f"User {user_id} performed {action} on {resource}")
    
    def data_change(self, user_id: str, table: str, record_id: str, operation: str, changes: Dict[str, Any] = None):
        """Log data changes."""
        self.logger.info(f"Data {operation} - Table: {table}, ID: {record_id}, User: {user_id}")
    
    def admin_action(self, admin_id: str, action: str, target: str, details: Dict[str, Any] = None):
        """Log administrative actions."""
        self.logger.warning(f"Admin action - {admin_id} performed {action} on {target}")


def setup_logging():
    """Configure logging for the application."""
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Setup formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    security_formatter = logging.Formatter(
        '%(asctime)s - SECURITY - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    audit_formatter = logging.Formatter(
        '%(asctime)s - AUDIT - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup handlers
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(detailed_formatter)
    
    # Main app log file
    app_handler = logging.handlers.RotatingFileHandler(
        'logs/app.log', maxBytes=10485760, backupCount=5
    )
    app_handler.setLevel(logging.INFO)
    app_handler.setFormatter(detailed_formatter)
    
    # Error log file
    error_handler = logging.handlers.RotatingFileHandler(
        'logs/error.log', maxBytes=10485760, backupCount=5
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    
    # Security log file
    security_handler = logging.handlers.RotatingFileHandler(
        'logs/security.log', maxBytes=10485760, backupCount=10
    )
    security_handler.setLevel(logging.INFO)
    security_handler.setFormatter(security_formatter)
    
    # Audit log file
    audit_handler = logging.handlers.RotatingFileHandler(
        'logs/audit.log', maxBytes=10485760, backupCount=10
    )
    audit_handler.setLevel(logging.INFO)
    audit_handler.setFormatter(audit_formatter)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(app_handler)
    root_logger.addHandler(error_handler)
    
    # Configure security logger
    security_logger_instance = logging.getLogger('security')
    security_logger_instance.setLevel(logging.INFO)
    security_logger_instance.addHandler(security_handler)
    security_logger_instance.addHandler(console_handler)
    security_logger_instance.propagate = False
    
    # Configure audit logger
    audit_logger_instance = logging.getLogger('audit')
    audit_logger_instance.setLevel(logging.INFO)
    audit_logger_instance.addHandler(audit_handler)
    audit_logger_instance.addHandler(console_handler)
    audit_logger_instance.propagate = False
    
    # Configure uvicorn loggers
    uvicorn_logger = logging.getLogger('uvicorn')
    uvicorn_logger.addHandler(app_handler)
    
    uvicorn_access_logger = logging.getLogger('uvicorn.access')
    uvicorn_access_logger.addHandler(app_handler)
    
    # Create and return logger instances
    global security_logger, audit_logger
    security_logger = SecurityLogger()
    audit_logger = AuditLogger()
    
    return security_logger, audit_logger


# Initialize loggers as None - they will be created when setup_logging is called
security_logger = None
audit_logger = None
