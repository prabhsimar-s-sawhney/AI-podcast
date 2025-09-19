from fastapi import APIRouter, Depends, HTTPException, Response, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials, OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.dependencies.db import get_db
from app.models import Customer
from app.utils.auth import verify_password, create_access_token, get_current_user, ACCESS_TOKEN_EXPIRE_MINUTES, get_password_hash
from app.utils.password_generator import generate_password
from app.services.email_service import email_service
from pydantic import BaseModel, EmailStr
from typing import Optional
import logging
import os

logger = logging.getLogger(__name__)

router = APIRouter()
security = HTTPBearer()

class LoginRequest(BaseModel):
    email: str
    password: str

class SignupRequest(BaseModel):
    email: EmailStr

class CreditUpdateRequest(BaseModel):
    credit_balance: int

def get_cookie_security_settings():
    """Get cookie security settings based on environment"""
    environment = os.getenv("ENVIRONMENT", "development")
    is_production = environment == "production"
    
    return {
        "secure": is_production,  # True for HTTPS in production
        "samesite": "lax" if not is_production else "none" if is_production else "lax",
        "domain": None  # Let browser determine domain
    }

@router.post("/api/auth/login")
async def login(
    request: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db)
):
    # Get customer from database
    stmt = select(Customer).where(Customer.email == request.email)
    result = await db.execute(stmt)
    customer = result.scalar_one_or_none()
    
    if not customer or not verify_password(request.password, customer.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create access token
    access_token = create_access_token({"sub": customer.email})
    
    # Get security settings
    cookie_settings = get_cookie_security_settings()
    
    # Set cookie with proper configuration
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=cookie_settings["secure"],
        samesite=cookie_settings["samesite"],
        max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # Convert minutes to seconds
        path="/",
        domain=cookie_settings["domain"]
    )
    
    return {
        "id": customer.id,
        "email": customer.email,
        "credit_balance": customer.credit_balance
    }

@router.post("/api/auth/signup")
async def signup(
    request: SignupRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new user account by email and send password via SES
    """
    try:
        # Check if user already exists
        stmt = select(Customer).where(Customer.email == request.email)
        result = await db.execute(stmt)
        existing_customer = result.scalar_one_or_none()
        
        if existing_customer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Generate password
        password = generate_password()
        hashed_password = get_password_hash(password)
        
        # Create new customer
        new_customer = Customer(
            email=request.email,
            hashed_password=hashed_password,
            credit_balance=30  # Give new users 30 minutes of free credits
        )
        
        db.add(new_customer)
        await db.commit()
        await db.refresh(new_customer)
        
        # Send password via email
        email_sent = await email_service.send_password_email(request.email, password)
        
        if not email_sent:
            # If email fails, we could either:
            # 1. Delete the user and raise an error, or
            # 2. Keep the user and log the error
            # For now, we'll keep the user but log the error
            logger.error(f"Failed to send welcome email to {request.email}")
        
        logger.info(f"New user signed up: {request.email}")
        
        return {
            "message": "Account created successfully! Check your email for your password.",
            "email_sent": email_sent
        }
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        logger.error(f"Signup error for {request.email}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create account. Please try again."
        )

@router.post("/api/auth/logout")
async def logout(response: Response):
    cookie_settings = get_cookie_security_settings()
    
    response.delete_cookie(
        key="access_token",
        path="/",
        secure=cookie_settings["secure"],
        httponly=True,
        samesite=cookie_settings["samesite"],
        domain=cookie_settings["domain"]
    )
    return {"message": "Logged out successfully"}

@router.get("/api/auth/me")
async def get_current_customer_info(
    current_customer: Customer = Depends(get_current_user)
):
    return {
        "id": current_customer.id,
        "email": current_customer.email,
        "credit_balance": current_customer.credit_balance
    }

@router.post("/api/auth/update-credits")
async def update_credits(
    request: CreditUpdateRequest,
    current_customer: Customer = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if request.credit_balance < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Credit balance cannot be negative"
        )

    current_customer.credit_balance = request.credit_balance
    await db.commit()
    await db.refresh(current_customer)

    return {
        "id": current_customer.id,
        "email": current_customer.email,
        "credit_balance": current_customer.credit_balance
    }