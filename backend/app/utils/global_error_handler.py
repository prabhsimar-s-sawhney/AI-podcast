from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exception_handlers import http_exception_handler
import logging
from typing import Union

logger = logging.getLogger(__name__)

async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler that catches any unhandled exceptions
    and returns safe, generic error messages to users.
    """
    # Log the actual error details for debugging
    logger.error(
        f"Unhandled exception in {request.method} {request.url}: {str(exc)}", 
        exc_info=True
    )
    
    # Return a generic error message to the user
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please try again later."
        }
    )

async def http_exception_middleware(request: Request, exc: HTTPException) -> JSONResponse:
    """
    Middleware to handle HTTPExceptions and ensure no sensitive details leak.
    """
    # For authentication errors, allow specific messages for login endpoint
    if exc.status_code == 401:
        # Log the original error for debugging
        logger.warning(f"Auth error in {request.method} {request.url}: {exc.detail}")
        
        # For login endpoint, allow specific error messages like "Invalid credentials"
        if request.url.path == "/api/auth/login" and exc.detail == "Invalid credentials":
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid credentials"}
            )
        
        # For other 401 errors, return generic message
        return JSONResponse(
            status_code=401,
            content={"detail": "Authentication required. Please log in."}
        )
    
    # For authorization errors, ensure generic messages
    if exc.status_code == 403:
        logger.warning(f"Auth error in {request.method} {request.url}: {exc.detail}")
        return JSONResponse(
            status_code=403,
            content={"detail": "Access denied."}
        )
    
    # For server errors, ensure no internal details are exposed
    if exc.status_code >= 500:
        logger.error(f"Server error in {request.method} {request.url}: {exc.detail}")
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": "A server error occurred. Please try again later."}
        )
    
    # For client errors (4xx), pass through as they're usually safe
    return await http_exception_handler(request, exc)

def setup_error_handlers(app):
    """Setup global error handlers for the FastAPI app."""
    app.add_exception_handler(Exception, global_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_middleware)
