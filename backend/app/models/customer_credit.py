# backend/app/db/models/customer_credit.py
from sqlalchemy import Column, Integer, ForeignKey, DateTime, func, String
from sqlalchemy.orm import relationship
from app.db.session import Base

class CustomerCredit(Base):
    __tablename__ = "customer_credits"

    id           = Column(Integer, primary_key=True, index=True)
    customer_id  = Column(Integer, ForeignKey("customers.id"), nullable=False)
    change       = Column(Integer, nullable=False)      # e.g. +10 on purchase, −1 on use
    reason       = Column(String, nullable=True)        # e.g. "purchase", "podcast_generate"
    created_at   = Column(DateTime(timezone=True), server_default=func.now())

    customer     = relationship("Customer", back_populates="credit_history")
