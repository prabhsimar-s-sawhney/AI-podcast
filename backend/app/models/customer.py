from sqlalchemy import (
    Column, Integer, String, DateTime, Enum, func
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.association import user_genres

class Customer(Base):
    __tablename__ = "customers"

    id              = Column(Integer, primary_key=True, index=True)
    email           = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age             = Column(Integer, nullable=True)
    gender          = Column(
                        Enum("male","female","other", name="gender_enum"),
                        nullable=True
                     )
    credit_balance  = Column(Integer, default=0)            # running balance
    created_at      = Column(DateTime(timezone=True), server_default=func.now())
    updated_at      = Column(
                        DateTime(timezone=True),
                        server_default=func.now(),
                        onupdate=func.now()
                     )

    # relations
    podcasts         = relationship("Podcast", back_populates="customer")
    preferred_genres = relationship(
                          "Genre",
                          secondary=user_genres,
                          back_populates="users"
                       )
    credit_history   = relationship(
                          "CustomerCredit",
                          back_populates="customer",
                          order_by="CustomerCredit.created_at"
                       )
