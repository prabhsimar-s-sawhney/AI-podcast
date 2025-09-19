from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.db.session import Base
from app.models.association import podcast_genres, user_genres
from .customer import user_genres

class Genre(Base):
    __tablename__ = "genres"

    id       = Column(Integer, primary_key=True, index=True)
    name     = Column(String, unique=True, nullable=False)

    podcasts = relationship(
                   "Podcast",
                   secondary=podcast_genres,
                   back_populates="genres"
               )
    users    = relationship(
                   "Customer",
                   secondary=user_genres,
                   back_populates="preferred_genres"
               )
