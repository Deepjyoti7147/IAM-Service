from cassandra.cluster import Cluster
from cassandra.auth import PlainTextAuthProvider
from cassandra.policies import DCAwareRoundRobinPolicy
from typing import Optional
import logging

from .config import settings

logger = logging.getLogger(__name__)


class CassandraConnection:
    def __init__(self):
        self.cluster = None
        self.session = None
        self.keyspace = settings.cassandra_keyspace
        
    def connect(self):
        """Connect to Cassandra cluster"""
        try:
            # Authentication (if required)
            auth_provider = None
            if settings.cassandra_username and settings.cassandra_password:
                auth_provider = PlainTextAuthProvider(
                    username=settings.cassandra_username,
                    password=settings.cassandra_password
                )
            
            # Load balancing policy
            load_balancing_policy = DCAwareRoundRobinPolicy(
                local_dc=settings.cassandra_datacenter
            )
            
            # Create cluster connection
            self.cluster = Cluster(
                contact_points=settings.cassandra_hosts,
                port=settings.cassandra_port,
                auth_provider=auth_provider,
                load_balancing_policy=load_balancing_policy,
                protocol_version=4
            )
            
            # Connect to cluster
            self.session = self.cluster.connect()
            
            # Create keyspace if it doesn't exist
            self.create_keyspace()
            
            # Use the keyspace
            self.session.set_keyspace(self.keyspace)
            
            # Create tables
            self.create_tables()
            
            logger.info(f"Connected to Cassandra keyspace: {self.keyspace}")
            return self.session
            
        except Exception as e:
            logger.error(f"Failed to connect to Cassandra: {e}")
            raise
    
    def create_keyspace(self):
        """Create keyspace for IAM service"""
        keyspace_query = f"""
        CREATE KEYSPACE IF NOT EXISTS {self.keyspace}
        WITH REPLICATION = {{
            'class': 'SimpleStrategy',
            'replication_factor': {settings.cassandra_replication_factor}
        }}
        """
        self.session.execute(keyspace_query)
        logger.info(f"Keyspace {self.keyspace} created/verified")
    
    def create_tables(self):
        """Create IAM tables in Cassandra"""
        
        # Users table
        users_table = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.users (
            id UUID PRIMARY KEY,
            username TEXT,
            email TEXT,
            full_name TEXT,
            hashed_password TEXT,
            is_active BOOLEAN,
            is_superuser BOOLEAN,
            is_verified BOOLEAN,
            mfa_enabled BOOLEAN,
            mfa_secret TEXT,
            phone_number TEXT,
            department TEXT,
            job_title TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP,
            last_login TIMESTAMP
        )
        """
        
        # Users by username index
        users_by_username = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.users_by_username (
            username TEXT PRIMARY KEY,
            user_id UUID,
            email TEXT,
            created_at TIMESTAMP
        )
        """
        
        # Users by email index
        users_by_email = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.users_by_email (
            email TEXT PRIMARY KEY,
            user_id UUID,
            username TEXT,
            created_at TIMESTAMP
        )
        """
        
        # Refresh tokens table
        refresh_tokens_table = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.refresh_tokens (
            token TEXT PRIMARY KEY,
            user_id UUID,
            expires_at TIMESTAMP,
            is_revoked BOOLEAN,
            created_at TIMESTAMP
        )
        """
        
        # User sessions table
        user_sessions = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.user_sessions (
            user_id UUID,
            session_id TEXT,
            ip_address TEXT,
            user_agent TEXT,
            created_at TIMESTAMP,
            last_activity TIMESTAMP,
            is_active BOOLEAN,
            PRIMARY KEY (user_id, session_id)
        ) WITH CLUSTERING ORDER BY (session_id DESC)
        """
        
        # API Keys table
        api_keys_table = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.api_keys (
            key_id TEXT PRIMARY KEY,
            user_id UUID,
            name TEXT,
            key_hash TEXT,
            is_active BOOLEAN,
            permissions TEXT,
            last_used TIMESTAMP,
            usage_count COUNTER,
            expires_at TIMESTAMP,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
        """
        
        # Roles table
        roles_table = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.roles (
            id UUID PRIMARY KEY,
            name TEXT,
            description TEXT,
            is_system_role BOOLEAN,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
        """
        
        # User roles mapping
        user_roles = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.user_roles (
            user_id UUID,
            role_id UUID,
            role_name TEXT,
            assigned_at TIMESTAMP,
            assigned_by UUID,
            PRIMARY KEY (user_id, role_id)
        )
        """
        
        # Permissions table
        permissions_table = f"""
        CREATE TABLE IF NOT EXISTS {self.keyspace}.permissions (
            id UUID PRIMARY KEY,
            name TEXT,
            description TEXT,
            resource TEXT,
            action TEXT,
            created_at TIMESTAMP,
            updated_at TIMESTAMP
        )
        """
        
        # Execute all table creation queries
        tables = [
            users_table,
            users_by_username,
            users_by_email,
            refresh_tokens_table,
            user_sessions,
            api_keys_table,
            roles_table,
            user_roles,
            permissions_table
        ]
        
        for table_query in tables:
            self.session.execute(table_query)
        
        logger.info("All IAM tables created/verified in Cassandra")
    
    def disconnect(self):
        """Disconnect from Cassandra"""
        if self.cluster:
            self.cluster.shutdown()
            logger.info("Disconnected from Cassandra")


# Global Cassandra connection
cassandra_db = CassandraConnection()


def get_cassandra_session():
    """Get Cassandra session for dependency injection"""
    if not cassandra_db.session:
        cassandra_db.connect()
    return cassandra_db.session


def init_cassandra():
    """Initialize Cassandra connection"""
    return cassandra_db.connect()
