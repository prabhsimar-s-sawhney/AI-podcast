import logging
import re
from typing import Any

class SensitiveDataFilter(logging.Filter):
    """
    Logging filter to redact sensitive information from log messages.
    This prevents accidentally logging passwords, tokens, or other sensitive data.
    """
    
    # Patterns for sensitive data that should be redacted
    SENSITIVE_PATTERNS = [
        # Passwords and secrets
        (re.compile(r'password["\']?\s*[:=]\s*["\']?([^"\'\s,}]+)', re.IGNORECASE), 'password=***'),
        (re.compile(r'secret["\']?\s*[:=]\s*["\']?([^"\'\s,}]+)', re.IGNORECASE), 'secret=***'),
        (re.compile(r'token["\']?\s*[:=]\s*["\']?([^"\'\s,}]+)', re.IGNORECASE), 'token=***'),
        (re.compile(r'key["\']?\s*[:=]\s*["\']?([^"\'\s,}]+)', re.IGNORECASE), 'key=***'),
        
        # Database connection strings
        (re.compile(r'postgresql://[^:]+:([^@]+)@', re.IGNORECASE), 'postgresql://user:***@'),
        (re.compile(r'mysql://[^:]+:([^@]+)@', re.IGNORECASE), 'mysql://user:***@'),
        
        # Email addresses (partially redact)
        (re.compile(r'([a-zA-Z0-9._%+-]+)@([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'), r'\1***@\2'),
        
        # IP addresses (partially redact)
        (re.compile(r'\b(\d{1,3}\.\d{1,3}\.\d{1,3}\.)\d{1,3}\b'), r'\1***'),
        
        # JWT tokens
        (re.compile(r'eyJ[A-Za-z0-9+/=]+\.eyJ[A-Za-z0-9+/=]+\.[A-Za-z0-9+/=]+'), 'jwt_token_***'),
        
        # Credit card numbers
        (re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'), 'card_***'),
        
        # Social security numbers
        (re.compile(r'\b\d{3}-\d{2}-\d{4}\b'), 'ssn_***'),
    ]
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Filter and redact sensitive information from log records."""
        if hasattr(record, 'msg') and record.msg:
            record.msg = self.redact_sensitive_data(str(record.msg))
        
        if hasattr(record, 'args') and record.args:
            record.args = tuple(
                self.redact_sensitive_data(str(arg)) if isinstance(arg, str) else arg
                for arg in record.args
            )
        
        return True
    
    def redact_sensitive_data(self, text: str) -> str:
        """Redact sensitive data from a text string."""
        for pattern, replacement in self.SENSITIVE_PATTERNS:
            text = pattern.sub(replacement, text)
        return text

def setup_secure_logging():
    """
    Setup secure logging configuration that prevents sensitive data exposure.
    """
    # Create the sensitive data filter
    sensitive_filter = SensitiveDataFilter()
    
    # Apply filter to all loggers
    root_logger = logging.getLogger()
    for handler in root_logger.handlers:
        handler.addFilter(sensitive_filter)
    
    # Also apply to specific loggers we use
    app_loggers = [
        'app.api.routes.auth',
        'app.api.routes.podcast', 
        'app.utils.auth',
        'app.services',
        'uvicorn.access',
        'uvicorn.error'
    ]
    
    for logger_name in app_loggers:
        logger = logging.getLogger(logger_name)
        for handler in logger.handlers:
            handler.addFilter(sensitive_filter)

class SecureFormatter(logging.Formatter):
    """
    Custom formatter that ensures consistent secure formatting.
    """
    
    def format(self, record: logging.LogRecord) -> str:
        # Apply base formatting
        formatted = super().format(record)
        
        # Additional security checks
        if 'password' in formatted.lower() and '***' not in formatted:
            # If somehow password made it through, redact the entire line
            return f"{record.levelname} {record.asctime} [REDACTED] Sensitive data detected in log"
        
        return formatted

# Security logging configuration
SECURE_LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'secure': {
            '()': SecureFormatter,
            'format': '%(levelname)s %(asctime)s [%(name)s] %(message)s',
            'datefmt': '%Y-%m-%d %H:%M:%S'
        }
    },
    'filters': {
        'sensitive_data': {
            '()': SensitiveDataFilter,
        }
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'secure',
            'filters': ['sensitive_data'],
            'stream': 'ext://sys.stdout'
        },
        'file': {
            'class': 'logging.FileHandler',
            'formatter': 'secure', 
            'filters': ['sensitive_data'],
            'filename': 'app.log',
            'mode': 'a'
        }
    },
    'loggers': {
        'app': {
            'level': 'INFO',
            'handlers': ['console', 'file'],
            'propagate': False
        },
        'uvicorn': {
            'level': 'INFO', 
            'handlers': ['console'],
            'propagate': False
        }
    },
    'root': {
        'level': 'WARNING',
        'handlers': ['console']
    }
}
