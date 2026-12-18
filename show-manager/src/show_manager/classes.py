from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional, Any

from .database import init_db
from .service import ShowManagerService


def ensure_user(func: Callable[..., Any]) -> Callable[..., Any]:
    """Decorator to guard functions that require an existing user by name."""

    def wrapper(manager: "ShowManager", user_name: str, *args, **kwargs):
        user = manager._get_user(user_name)
        if not user:
            print(f"User '{user_name}' not found.")
            return None
        return func(manager, user, *args, **kwargs)

    return wrapper


@dataclass
class SimpleShow:
    """Small value object for printing in the text UI."""

    id: int
    title: str
    genre: str
    duration: int
    rating: float

    def __len__(self):
        return self.duration

    def __repr__(self):
        return f"Show('{self.title}', '{self.genre}', {self.duration}, {self.rating})"


class ShowManager:
    """Compatibility layer over the DB-backed service used by the text UI."""

    def __init__(self):
        init_db()
        self._service = ShowManagerService()

    def _get_user(self, name: str):
        return self._service.get_user_by_name(name.strip())

    def _get_show(self, title: str):
        return self._service.get_show_by_title(title.strip())

    def create_user(self, name: str):
        try:
            self._service.create_user(name)
            print("User created.")
        except ValueError as exc:
            print(str(exc))

    def add_show(self, title: str, genre: str, duration: int, rating: float):
        try:
            self._service.create_show(title, genre, duration, rating)
            print("Show added.")
        except ValueError as exc:
            print(str(exc))

    @ensure_user
    def add_to_watchlist(self, user, title: str):
        show = self._get_show(title)
        if not show:
            print("Show is not in the library.")
            return
        if self._service.add_to_watchlist(user.id, show.id):
            print("Added to watchlist.")
        else:
            print("Show is already in the watchlist or watched list.")

    @ensure_user
    def raw_watchlist(self, user) -> list[str]:
        shows = self._service.get_watchlist(user.id)
        return [show.title for show in shows] if shows is not None else []

    @ensure_user
    def watchlist_details(self, user) -> list[SimpleShow]:
        shows = self._service.get_watchlist(user.id)
        if shows is None:
            return []
        return [SimpleShow(s.id, s.title, s.genre, s.duration, s.rating) for s in shows]

    @ensure_user
    def mark_watched(self, user, title: str, rating: float):
        if not 0.0 <= rating <= 10.0:
            print("Rating must be between 0 and 10.")
            return
        show = self._get_show(title)
        if not show:
            print("Show is not in the library.")
            return
        if self._service.mark_watched(user.id, show.id, rating):
            print("Marked as watched.")
        else:
            print("Could not mark as watched.")

    @ensure_user
    def recommendations(self, user) -> list[SimpleShow]:
        recs = self._service.recommendations(user.id) or []
        return [SimpleShow(s.id, s.title, s.genre, s.duration, s.rating) for s in recs]

    @ensure_user
    def statistics(self, user) -> Optional[dict]:
        return self._service.statistics(user.id)

    def save(self):
        print("Data is stored in SQLite automatically.")

    def load(self):
        # DB initialization happens in __init__
        print("Database ready.")
