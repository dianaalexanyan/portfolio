from __future__ import annotations

from typing import Iterable, List, Optional

from sqlalchemy import select, func, delete, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from .database import SessionLocal
from .models import Show, User, Watchlist, WatchedShow


class ShowManagerService:
    """Database-backed implementation of the show manager operations."""

    def __init__(self, session_factory=SessionLocal):
        # Ensure tables exist even if init_db was not called elsewhere.
        try:
            from .database import init_db

            init_db()
        except Exception:
            # Best-effort; session creation will surface real errors.
            pass
        self._session_factory = session_factory

    def _session(self) -> Session:
        return self._session_factory()

    # --- User CRUD ---
    def create_user(self, name: str) -> User:
        with self._session() as session:
            user = User(name=name.strip())
            session.add(user)
            try:
                session.commit()
            except IntegrityError as exc:
                session.rollback()
                raise ValueError("User already exists") from exc
            session.refresh(user)
            return user

    def list_users(self) -> List[User]:
        with self._session() as session:
            return session.scalars(select(User)).all()

    def get_user(self, user_id: int) -> Optional[User]:
        with self._session() as session:
            return session.get(User, user_id)

    def get_user_by_name(self, name: str) -> Optional[User]:
        with self._session() as session:
            return session.scalar(select(User).where(User.name == name.strip()))

    def update_user(self, user_id: int, *, name: Optional[str] = None) -> Optional[User]:
        with self._session() as session:
            user = session.get(User, user_id)
            if not user:
                return None
            if name:
                user.name = name.strip()
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValueError("User name already exists")
            session.refresh(user)
            return user

    def delete_user(self, user_id: int) -> bool:
        with self._session() as session:
            user = session.get(User, user_id)
            if not user:
                return False
            # Delete through the session so the watchlist and history go too.
            session.delete(user)
            session.commit()
            return True

    # --- Show CRUD ---
    def create_show(self, title: str, genre: str, duration: int, rating: float) -> Show:
        with self._session() as session:
            show = Show(
                title=title.strip(),
                genre=genre.strip(),
                duration=int(duration),
                rating=float(rating),
            )
            session.add(show)
            try:
                session.commit()
            except IntegrityError as exc:
                session.rollback()
                raise ValueError("Show already exists") from exc
            session.refresh(show)
            return show

    def list_shows(self) -> List[Show]:
        with self._session() as session:
            return session.scalars(select(Show)).all()

    def get_show(self, show_id: int) -> Optional[Show]:
        with self._session() as session:
            return session.get(Show, show_id)

    def get_show_by_title(self, title: str) -> Optional[Show]:
        with self._session() as session:
            return session.scalar(select(Show).where(Show.title == title.strip()))

    def update_show(
        self,
        show_id: int,
        *,
        title: Optional[str] = None,
        genre: Optional[str] = None,
        duration: Optional[int] = None,
        rating: Optional[float] = None,
    ) -> Optional[Show]:
        with self._session() as session:
            show = session.get(Show, show_id)
            if not show:
                return None
            if title:
                show.title = title.strip()
            if genre:
                show.genre = genre.strip()
            if duration is not None:
                show.duration = int(duration)
            if rating is not None:
                show.rating = float(rating)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                raise ValueError("Show title already exists")
            session.refresh(show)
            return show

    def delete_show(self, show_id: int) -> bool:
        with self._session() as session:
            show = session.get(Show, show_id)
            if not show:
                return False
            # Delete through the session so the watchlist and history go too.
            session.delete(show)
            session.commit()
            return True

    # --- Watchlist and watched operations ---
    def add_to_watchlist(self, user_id: int, show_id: int) -> bool:
        with self._session() as session:
            if not session.get(User, user_id) or not session.get(Show, show_id):
                return False
            entry = Watchlist(user_id=user_id, show_id=show_id)
            session.add(entry)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                return False
            return True

    def get_watchlist(self, user_id: int) -> Optional[List[Show]]:
        with self._session() as session:
            if not session.get(User, user_id):
                return None
            stmt = (
                select(Show)
                .join(Watchlist, Watchlist.show_id == Show.id)
                .where(Watchlist.user_id == user_id)
            )
            return session.scalars(stmt).all()

    def mark_watched(self, user_id: int, show_id: int, rating: float) -> bool:
        with self._session() as session:
            if not session.get(User, user_id) or not session.get(Show, show_id):
                return False
            session.execute(
                delete(Watchlist).where(
                    Watchlist.user_id == user_id, Watchlist.show_id == show_id
                )
            )
            entry = WatchedShow(user_id=user_id, show_id=show_id, user_rating=float(rating))
            session.add(entry)
            try:
                session.commit()
            except IntegrityError:
                session.rollback()
                # Already marked; just update rating
                session.execute(
                    update(WatchedShow)
                    .where(WatchedShow.user_id == user_id, WatchedShow.show_id == show_id)
                    .values(user_rating=float(rating))
                )
                session.commit()
            return True

    def get_watched(self, user_id: int) -> Optional[list[dict]]:
        with self._session() as session:
            if not session.get(User, user_id):
                return None
            stmt = (
                select(WatchedShow)
                .options(selectinload(WatchedShow.show))
                .where(WatchedShow.user_id == user_id)
            )
            entries = session.scalars(stmt).all()
            return [
                {
                    "show": entry.show,
                    "user_rating": entry.user_rating,
                }
                for entry in entries
            ]

    # --- Derived data ---
    def recommendations(self, user_id: int) -> Optional[List[Show]]:
        with self._session() as session:
            if not session.get(User, user_id):
                return None
            liked_genres = session.scalars(
                select(Show.genre)
                .join(WatchedShow, WatchedShow.show_id == Show.id)
                .where(WatchedShow.user_id == user_id)
            ).all()
            liked_genres_set = set(liked_genres)

            watched_or_queued = set(
                session.scalars(
                    select(Show.id)
                    .join(WatchedShow, WatchedShow.show_id == Show.id)
                    .where(WatchedShow.user_id == user_id)
                ).all()
            ) | set(
                session.scalars(
                    select(Show.id)
                    .join(Watchlist, Watchlist.show_id == Show.id)
                    .where(Watchlist.user_id == user_id)
                ).all()
            )

            stmt = select(Show)
            if liked_genres_set:
                stmt = stmt.where(Show.genre.in_(liked_genres_set))
            picks = [
                show for show in session.scalars(stmt).all() if show.id not in watched_or_queued
            ]
            if picks:
                return picks
            fallback_stmt = select(Show).where(Show.id.not_in(watched_or_queued))
            return session.scalars(fallback_stmt).all()

    def statistics(self, user_id: int) -> Optional[dict]:
        with self._session() as session:
            if not session.get(User, user_id):
                return None
            total_minutes = session.scalar(
                select(func.coalesce(func.sum(Show.duration), 0))
                .join(WatchedShow, WatchedShow.show_id == Show.id)
                .where(WatchedShow.user_id == user_id)
            ) or 0
            watched_count = session.scalar(
                select(func.count(WatchedShow.id)).where(WatchedShow.user_id == user_id)
            ) or 0
            genres = dict(
                session.execute(
                    select(Show.genre, func.count(WatchedShow.id))
                    .join(WatchedShow, WatchedShow.show_id == Show.id)
                    .where(WatchedShow.user_id == user_id)
                    .group_by(Show.genre)
                ).all()
            )
            return {
                "total_minutes": int(total_minutes),
                "watched_count": int(watched_count),
                "genres": genres,
            }

    # --- Bulk helpers for initializer ---
    def bulk_create_shows(self, shows: Iterable[dict]) -> None:
        records = [
            Show(
                title=item["title"].strip(),
                genre=item["genre"].strip(),
                duration=int(item["duration"]),
                rating=float(item["rating"]),
            )
            for item in shows
        ]
        if not records:
            return
        with self._session() as session:
            session.add_all(records)
            session.commit()

    def bulk_create_users(self, users: Iterable[dict]) -> List[User]:
        records = [User(name=item["name"].strip()) for item in users]
        if not records:
            return []
        with self._session() as session:
            session.add_all(records)
            session.commit()
            for user in records:
                session.refresh(user)
            return records

    def add_watchlists(self, user: User, titles: List[str]) -> None:
        with self._session() as session:
            user_db = session.get(User, user.id)
            shows = session.scalars(select(Show).where(Show.title.in_(titles))).all()
            for show in shows:
                session.add(Watchlist(user_id=user_db.id, show_id=show.id))
            session.commit()

    def add_watched(self, user: User, ratings: dict) -> None:
        with self._session() as session:
            user_db = session.get(User, user.id)
            shows = session.scalars(select(Show).where(Show.title.in_(ratings.keys()))).all()
            for show in shows:
                session.add(
                    WatchedShow(
                        user_id=user_db.id,
                        show_id=show.id,
                        user_rating=float(ratings[show.title]),
                    )
                )
            session.commit()
