import os
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("Missing DATABASE_URL in environment")

# Email configuration
FROM_EMAIL = os.getenv("FROM_EMAIL", "s@nyze.live")

# SMTP Configuration for Gmail
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")

def get_openai_client():
    """Return an initialized OpenAI client."""
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_async_openai_client():
    """Return an initialized async OpenAI client."""
    return AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def get_perplexity_key():
    """Return an initialized Perplexity client."""
    return os.getenv("PERPLEXITY_API_KEY")
