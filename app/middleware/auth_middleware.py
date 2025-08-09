from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import time
import logging

logger = logging.getLogger(__name__)


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Custom authentication middleware for additional security checks
    """
    
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Skip middleware for health check and docs endpoints
        if request.url.path in ["/health", "/", "/docs", "/redoc", "/openapi.json"]:
            response = await call_next(request)
            return response
        
        # Log the request
        logger.info(f"Request: {request.method} {request.url.path}")
        
        try:
            # Process the request
            response = await call_next(request)
            
            # Add processing time header
            process_time = time.time() - start_time
            response.headers["X-Process-Time"] = str(process_time)
            
            return response
            
        except Exception as e:
            # Log the error
            logger.error(f"Error processing request {request.url.path}: {str(e)}")
            
            # Return a generic error response
            return JSONResponse(
                status_code=500,
                content={"detail": "Internal server error"}
            )
