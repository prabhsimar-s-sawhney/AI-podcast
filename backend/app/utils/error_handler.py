from typing import Dict, Any
import logging
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

# Generic error messages that don't expose internal details
GENERIC_ERROR_MESSAGES = {
    "podcast_creation": "Unable to create podcast at this time. Please try again.",
    "podcast_fetch": "Unable to retrieve podcast information. Please try again.",
    "podcast_list": "Unable to load your podcasts. Please try again.",
    "podcast_play": "Unable to update play count. Please try again.",
    "top_podcasts": "Unable to load top podcasts. Please try again.",
    "script_fetch": "Unable to retrieve podcast script. Please try again.",
    "database_error": "A database error occurred. Please try again.",
    "authentication": "Authentication failed. Please log in again.",
    "authorization": "You don't have permission to access this resource.",
    "validation": "The provided data is invalid. Please check your input.",
    "rate_limit": "Too many requests. Please try again later.",
    "service_unavailable": "Service is temporarily unavailable. Please try again later.",
    "safety_violation": "The provided content violates our safety guidelines. Please modify your request and try again.",
    "generic": "An unexpected error occurred. Please try again."
}

class ErrorHandler:
    """
    Centralized error handling utility that ensures sensitive backend 
    error details are not exposed to users while maintaining proper logging.
    """
    
    @staticmethod
    def log_and_raise_safe_error(
        error: Exception,
        error_type: str = "generic",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        context: str = "",
        user_id: int = None
    ) -> None:
        """
        Log the actual error details internally and raise a safe HTTPException 
        with a generic user-friendly message.
        
        Args:
            error: The original exception that occurred
            error_type: Type of error for message lookup
            status_code: HTTP status code to return
            context: Additional context for logging
            user_id: User ID if available for logging
        """
        # Create detailed log message for internal use
        log_message = f"Error in {context}: {str(error)}"
        if user_id:
            log_message = f"User {user_id} - {log_message}"
            
        # Log the full error details internally
        logger.error(log_message, exc_info=True)
        
        # Get user-friendly message
        user_message = GENERIC_ERROR_MESSAGES.get(error_type, GENERIC_ERROR_MESSAGES["generic"])
        
        # Raise safe HTTPException
        raise HTTPException(status_code=status_code, detail=user_message)
    
    @staticmethod
    def handle_validation_error(error: Exception, context: str = "") -> None:
        """Handle validation errors with appropriate user feedback."""
        ErrorHandler.log_and_raise_safe_error(
            error=error,
            error_type="validation",
            status_code=status.HTTP_400_BAD_REQUEST,
            context=context
        )
    
    @staticmethod
    def handle_authentication_error(error: Exception, context: str = "") -> None:
        """Handle authentication errors."""
        ErrorHandler.log_and_raise_safe_error(
            error=error,
            error_type="authentication",
            status_code=status.HTTP_401_UNAUTHORIZED,
            context=context
        )
    
    @staticmethod
    def handle_authorization_error(error: Exception, context: str = "") -> None:
        """Handle authorization errors."""
        ErrorHandler.log_and_raise_safe_error(
            error=error,
            error_type="authorization",
            status_code=status.HTTP_403_FORBIDDEN,
            context=context
        )
    
    @staticmethod
    def handle_database_error(error: Exception, context: str = "", user_id: int = None) -> None:
        """Handle database-related errors."""
        ErrorHandler.log_and_raise_safe_error(
            error=error,
            error_type="database_error",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            context=context,
            user_id=user_id
        )

# Decorator for endpoint error handling
def safe_endpoint(error_type: str = "generic"):
    """
    Decorator to automatically handle exceptions in API endpoints.
    
    Usage:
        @safe_endpoint("podcast_creation")
        async def create_podcast(...):
            # endpoint code here
    """
    def decorator(func):
        async def wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except HTTPException:
                # Re-raise HTTP exceptions as they're already handled
                raise
            except Exception as e:
                ErrorHandler.log_and_raise_safe_error(
                    error=e,
                    error_type=error_type,
                    context=func.__name__
                )
        return wrapper
    return decorator
