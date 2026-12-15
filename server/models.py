import uuid
from typing import Optional, Any
from datetime import date, datetime, timezone, timedelta
from sqlalchemy import UUID, String, Date, CheckConstraint, DateTime, ForeignKey, Index, MetaData, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

class Base(DeclarativeBase):
     metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    })

def default_expiry() -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=1)

class User(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("username = lower(username)", name="username_lowercase"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(30), unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

class UserSession(Base):
    __tablename__ = "user_sessions"
    token_hash: Mapped[str] = mapped_column(String, primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=default_expiry)

class Album(Base):
    __tablename__ = "albums"
    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True) # MBID
    name: Mapped[str] = mapped_column(String)
    release_date: Mapped[Optional[date]] = mapped_column(Date)
    tracklist: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)

class Artist(Base):
    __tablename__ = "artists"
    id: Mapped[uuid.UUID] = mapped_column(UUID, primary_key=True) # MBID
    name: Mapped[str] = mapped_column(String)

class Review(Base):
    __tablename__ = "reviews"
    __table_args__ = (CheckConstraint("score >= 1 AND score <=10", name="valid_score"),)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    album_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("albums.id"), primary_key=True)
    score: Mapped[int]
    text: Mapped[Optional[str]]    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

Index("ix_reviews_album_id_created_at", Review.album_id, Review.created_at.desc())

class AlbumArtist(Base):
    __tablename__ = "album_artist"
    album_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("albums.id"), primary_key=True)
    artist_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("artists.id"), primary_key=True, index=True)
    position: Mapped[int]