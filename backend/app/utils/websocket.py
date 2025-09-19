import re
import asyncio
import os
from fastapi import WebSocket
import fnmatch

# Store active websocket connections by file_name
active_connections = {}

# Get environment-specific trusted origins
def get_trusted_origins():
    """Get trusted origins based on environment configuration"""
    base_origins = [
        "http://localhost",
        "https://localhost",
        "http://127.0.0.1",
        "https://127.0.0.1",
        "http://192.168.29.11",  # Local network access
        "http://192.168.1.1",   # Common router IP
        "http://192.168.0.1",   # Common router IP
    ]
    
    # Add custom origins from environment (this will include production IPs and domains)
    custom_origins = os.getenv("ALLOWED_ORIGINS", "").split(",")
    custom_origins = [origin.strip() for origin in custom_origins if origin.strip()]
    
    return base_origins + custom_origins

TRUSTED_ORIGINS = get_trusted_origins()

# More flexible origin checking for local development and common network patterns
TRUSTED_ORIGIN_REGEX = re.compile(r"^https?:\/\/([a-zA-Z0-9-]+\.)?nyze\.live$|^https?:\/\/192\.168\.\d+\.\d+$|^https?:\/\/127\.0\.0\.1(:\d+)?$|^https?:\/\/localhost(:\d+)?$")

def is_origin_allowed(origin: str) -> bool:
    return origin in TRUSTED_ORIGINS or bool(TRUSTED_ORIGIN_REGEX.match(origin))

# Ensure event loop
try:
    loop = asyncio.get_running_loop()
except RuntimeError:
    loop = asyncio.get_event_loop()


def register_connection(file_name: str, websocket: WebSocket):
    active_connections[file_name] = websocket


def unregister_connection(file_name: str):
    active_connections.pop(file_name, None)