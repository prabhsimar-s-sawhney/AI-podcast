from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from app.db.session import engine, Base
from app.api.routes.podcast import router as podcast_router
from app.api.routes.auth import router as auth_router
from app.utils.global_error_handler import setup_error_handlers
from app.utils.secure_logging import setup_secure_logging
import logging
import sys
import os

# Create FastAPI app
app = FastAPI()

# Setup secure logging to prevent sensitive data exposure
setup_secure_logging()

# Setup global error handlers for security
setup_error_handlers(app)

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(asctime)s [%(name)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
# Ensure all relevant loggers are set to INFO
logging.getLogger().setLevel(logging.INFO)
logging.getLogger("uvicorn").setLevel(logging.INFO)
logging.getLogger("uvicorn.error").setLevel(logging.INFO)
logging.getLogger("uvicorn.access").setLevel(logging.INFO)

import sqlalchemy.ext.asyncio

@app.on_event("startup")
async def on_startup():
    assert isinstance(engine, sqlalchemy.ext.asyncio.AsyncEngine), (
        f"engine is not async! got {type(engine)}"
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Mount static files
app.mount("/audio", StaticFiles(directory="static/audio"), name="audio")

# Include API Routers
app.include_router(podcast_router)
app.include_router(auth_router)

# CORS Middleware
# Get environment-specific origins
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",") if os.getenv("ALLOWED_ORIGINS") else []

# Base origins that are always allowed for development
base_origins = [
    "http://localhost:3000",  # Vite dev server
    "http://localhost",       # Local development
    "http://127.0.0.1",       # Local IP
]

# Add environment-specific origins
if ALLOWED_ORIGINS:
    base_origins.extend([origin.strip() for origin in ALLOWED_ORIGINS if origin.strip()])

app.add_middleware(
    CORSMiddleware,
    allow_origins=base_origins,
    allow_origin_regex=r"https?://.*\.nyze\.live$",  # Support both HTTP and HTTPS for nyze.live subdomains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)