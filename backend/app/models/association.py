# app/models/association.py

from sqlalchemy import Table, Column, ForeignKey
from app.db.session import Base

podcast_genres = Table(
    "podcast_genres",
    Base.metadata,
    Column("podcast_id", ForeignKey("podcasts.id"),   primary_key=True),
    Column("genre_id",   ForeignKey("genres.id"),     primary_key=True),
)

user_genres = Table(
    "user_genres",
    Base.metadata,
    Column("user_id",    ForeignKey("customers.id"),  primary_key=True),
    Column("genre_id",   ForeignKey("genres.id"),     primary_key=True),
)