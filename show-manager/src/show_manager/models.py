from __future__ import annotations

from sqlalchemy import Column, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .database import Base


class Show(Base):
    __tablename__ = "shows"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    genre: Mapped[str] = mapped_column(String(100), nullable=False)
    duration: Mapped[int] = mapped_column(Integer, nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)

    watchlist_entries: Mapped[list["Watchlist"]] = relationship(
        "Watchlist", back_populates="show", cascade="all, delete-orphan"
    )
    watched_entries: Mapped[list["WatchedShow"]] = relationship(
        "WatchedShow", back_populates="show", cascade="all, delete-orphan"
    )


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    watchlist_entries: Mapped[list["Watchlist"]] = relationship(
        "Watchlist", back_populates="user", cascade="all, delete-orphan"
    )
    watched_entries: Mapped[list["WatchedShow"]] = relationship(
        "WatchedShow", back_populates="user", cascade="all, delete-orphan"
    )


class Watchlist(Base):
    __tablename__ = "watchlists"
    __table_args__ = (UniqueConstraint("user_id", "show_id", name="uq_watchlist_user_show"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    show_id: Mapped[int] = mapped_column(ForeignKey("shows.id"), nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="watchlist_entries")
    show: Mapped["Show"] = relationship("Show", back_populates="watchlist_entries")


class WatchedShow(Base):
    __tablename__ = "watched_shows"
    __table_args__ = (UniqueConstraint("user_id", "show_id", name="uq_watched_user_show"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    show_id: Mapped[int] = mapped_column(ForeignKey("shows.id"), nullable=False)
    user_rating: Mapped[float] = mapped_column(Float, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="watched_entries")
    show: Mapped["Show"] = relationship("Show", back_populates="watched_entries")
