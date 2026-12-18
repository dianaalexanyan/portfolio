from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException
import uvicorn

from .database import init_db
from .schemas import (
    RecommendationOut,
    ShowCreate,
    ShowOut,
    ShowUpdate,
    StatsOut,
    UserCreate,
    UserOut,
    UserUpdate,
    WatchedOut,
)
from .service import ShowManagerService


def get_service():
    return ShowManagerService()


def create_app() -> FastAPI:
    init_db()
    app = FastAPI(title="Show Manager API", version="0.1.0")

    @app.get("/health")
    def health():
        return {"status": "ok"}

    # Show endpoints
    @app.post("/shows", response_model=ShowOut, status_code=201)
    def create_show(payload: ShowCreate, service: ShowManagerService = Depends(get_service)):
        try:
            show = service.create_show(**payload.model_dump())
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return show

    @app.get("/shows", response_model=list[ShowOut])
    def list_shows(service: ShowManagerService = Depends(get_service)):
        return service.list_shows()

    @app.get("/shows/{show_id}", response_model=ShowOut)
    def get_show(show_id: int, service: ShowManagerService = Depends(get_service)):
        show = service.get_show(show_id)
        if not show:
            raise HTTPException(status_code=404, detail="Show not found")
        return show

    @app.patch("/shows/{show_id}", response_model=ShowOut)
    def update_show(
        show_id: int, payload: ShowUpdate, service: ShowManagerService = Depends(get_service)
    ):
        try:
            show = service.update_show(show_id, **payload.model_dump(exclude_unset=True))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not show:
            raise HTTPException(status_code=404, detail="Show not found")
        return show

    @app.delete("/shows/{show_id}", status_code=204)
    def delete_show(show_id: int, service: ShowManagerService = Depends(get_service)):
        if not service.delete_show(show_id):
            raise HTTPException(status_code=404, detail="Show not found")

    # User endpoints
    @app.post("/users", response_model=UserOut, status_code=201)
    def create_user(payload: UserCreate, service: ShowManagerService = Depends(get_service)):
        try:
            user = service.create_user(payload.name)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return user

    @app.get("/users", response_model=list[UserOut])
    def list_users(service: ShowManagerService = Depends(get_service)):
        return service.list_users()

    @app.get("/users/{user_id}", response_model=UserOut)
    def get_user(user_id: int, service: ShowManagerService = Depends(get_service)):
        user = service.get_user(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    @app.patch("/users/{user_id}", response_model=UserOut)
    def update_user(
        user_id: int, payload: UserUpdate, service: ShowManagerService = Depends(get_service)
    ):
        try:
            user = service.update_user(user_id, **payload.model_dump(exclude_unset=True))
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    @app.delete("/users/{user_id}", status_code=204)
    def delete_user(user_id: int, service: ShowManagerService = Depends(get_service)):
        if not service.delete_user(user_id):
            raise HTTPException(status_code=404, detail="User not found")

    # Watchlist & watched endpoints
    @app.post("/users/{user_id}/watchlist/{show_id}", status_code=204)
    def add_to_watchlist(user_id: int, show_id: int, service: ShowManagerService = Depends(get_service)):
        if not service.add_to_watchlist(user_id, show_id):
            raise HTTPException(status_code=400, detail="User or show missing, or already added")

    @app.get("/users/{user_id}/watchlist", response_model=list[ShowOut])
    def get_watchlist(user_id: int, service: ShowManagerService = Depends(get_service)):
        watchlist = service.get_watchlist(user_id)
        if watchlist is None:
            raise HTTPException(status_code=404, detail="User not found")
        return watchlist

    @app.post("/users/{user_id}/watched/{show_id}", status_code=204)
    def mark_watched(
        user_id: int, show_id: int, rating: float, service: ShowManagerService = Depends(get_service)
    ):
        if not 0.0 <= rating <= 10.0:
            raise HTTPException(status_code=400, detail="Rating must be between 0 and 10")
        if not service.mark_watched(user_id, show_id, rating):
            raise HTTPException(status_code=400, detail="User or show missing")

    @app.get("/users/{user_id}/watched", response_model=list[WatchedOut])
    def get_watched(user_id: int, service: ShowManagerService = Depends(get_service)):
        entries = service.get_watched(user_id)
        if entries is None:
            raise HTTPException(status_code=404, detail="User not found")
        return entries

    @app.get("/users/{user_id}/recommendations", response_model=RecommendationOut)
    def recommendations(user_id: int, service: ShowManagerService = Depends(get_service)):
        recs = service.recommendations(user_id)
        if recs is None:
            raise HTTPException(status_code=404, detail="User not found")
        return {"recommendations": recs}

    @app.get("/users/{user_id}/stats", response_model=StatsOut)
    def stats(user_id: int, service: ShowManagerService = Depends(get_service)):
        stats_payload = service.statistics(user_id)
        if stats_payload is None:
            raise HTTPException(status_code=404, detail="User not found")
        return stats_payload

    return app


def run():
    uvicorn.run("show_manager.api:create_app", factory=True, host="127.0.0.1", port=8000)


app = create_app()
