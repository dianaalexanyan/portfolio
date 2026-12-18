from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ShowCreate(BaseModel):
    title: str = Field(..., min_length=1)
    genre: str = Field(..., min_length=1)
    duration: int = Field(..., ge=1)
    rating: float = Field(..., ge=0.0, le=10.0)


class ShowUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1)
    genre: Optional[str] = Field(None, min_length=1)
    duration: Optional[int] = Field(None, ge=1)
    rating: Optional[float] = Field(None, ge=0.0, le=10.0)


class ShowOut(BaseModel):
    id: int
    title: str
    genre: str
    duration: int
    rating: float

    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1)


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)


class UserOut(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class WatchlistOut(BaseModel):
    user: UserOut
    shows: List[ShowOut]


class WatchedOut(BaseModel):
    show: ShowOut
    user_rating: float


class RecommendationOut(BaseModel):
    recommendations: List[ShowOut]


class StatsOut(BaseModel):
    total_minutes: int
    watched_count: int
    genres: dict
