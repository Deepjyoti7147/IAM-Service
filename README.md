# IAM Service - Identity and Access Management System

A comprehensive Identity and Access Management (IAM) system built with Python, FastAPI, and SQLAlchemy.

## Features

- **User Authentication**: Secure user registration and login with password hashing
- **JWT Token Management**: Access and refresh token handling
- **Role-Based Access Control (RBAC)**: Flexible permission system with roles and policies
- **API Key Management**: Generate and manage API keys for service-to-service authentication
- **Multi-Factor Authentication**: TOTP-based 2FA support
- **Admin Dashboard**: Web interface for user and role management
- **RESTful API**: Complete REST API for all IAM operations

## Technology Stack

- **Backend**: FastAPI (Python 3.8+)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT tokens, bcrypt password hashing
- **Testing**: pytest
- **Documentation**: Automatic API docs with Swagger/OpenAPI

## Project Structure

```
iam-service/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration settings
│   ├── database.py             # Database connection and session management
│   ├── models/                 # SQLAlchemy models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── permission.py
│   │   └── api_key.py
│   ├── schemas/                # Pydantic schemas for request/response
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── role.py
│   │   ├── auth.py
│   │   └── api_key.py
│   ├── routers/                # API route handlers
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── roles.py
│   │   └── api_keys.py
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── user_service.py
│   │   ├── role_service.py
│   │   └── api_key_service.py
│   ├── utils/                  # Utility functions
│   │   ├── __init__.py
│   │   ├── security.py
│   │   ├── jwt_handler.py
│   │   └── validators.py
│   └── middleware/             # Custom middleware
│       ├── __init__.py
│       ├── auth_middleware.py
│       └── rate_limit.py
├── tests/                      # Test suite
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_users.py
│   └── test_roles.py
├── alembic/                    # Database migrations
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── docker-compose.yml         # Docker setup
├── Dockerfile                 # Container configuration
└── README.md                  # This file
```

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd iam-service
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Set up database**
   ```bash
   # Run migrations
   alembic upgrade head
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Documentation

Once the application is running, visit:
- Interactive API docs: http://localhost:8000/docs
- ReDoc documentation: http://localhost:8000/redoc

## Configuration

Key environment variables:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: JWT signing secret
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time
- `REFRESH_TOKEN_EXPIRE_DAYS`: Refresh token expiration time

## Usage Examples

### User Registration
```bash
curl -X POST "http://localhost:8000/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"username": "user@example.com", "password": "securepassword", "full_name": "John Doe"}'
```

### User Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
     -H "Content-Type: application/json" \
     -d '{"username": "user@example.com", "password": "securepassword"}'
```

### Access Protected Resources
```bash
curl -X GET "http://localhost:8000/users/me" \
     -H "Authorization: Bearer <your_access_token>"
```

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=app
```

## Docker Support

Build and run with Docker:
```bash
docker-compose up --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Run the test suite
6. Submit a pull request

## License

This project is licensed under the MIT License.
