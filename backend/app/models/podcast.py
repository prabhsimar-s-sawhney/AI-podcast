# backend/app/db/models/podcast.py
from sqlalchemy import (
    Column, Integer, Text, String, DateTime, ForeignKey, func
)
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.association import podcast_genres

class Podcast(Base):
    __tablename__ = "podcasts"

    id             = Column(Integer, primary_key=True, index=True)
    prompt         = Column(Text, nullable=False)
    audio_url      = Column(String, nullable=False)      # link to generated audio
    file_name      = Column(String, nullable=True)       # original filename if needed
    final_script   = Column(Text, nullable=True)         # your generated transcript
    status         = Column(String, default="processing", index=True)
    model_used     = Column(String, nullable=True)       # e.g. "gpt-4o-mini"
    title          = Column(String, nullable=True)       # AI-generated podcast title
    play_count     = Column(Integer, default=0)          # number of times played
    created_at     = Column(DateTime(timezone=True), server_default=func.now())
    completed_at   = Column(DateTime(timezone=True), nullable=True)
    customer_id    = Column(Integer, ForeignKey("customers.id"), nullable=True)

    # relations
    customer       = relationship("Customer", back_populates="podcasts")
    genres         = relationship(
                         "Genre",
                         secondary=podcast_genres,
                         back_populates="podcasts"
                     )