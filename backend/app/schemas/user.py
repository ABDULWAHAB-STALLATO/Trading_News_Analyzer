from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_admin: bool
    timezone: str
    language: str
    theme: str
    currency: str
    notifications_enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None
    theme: Optional[str] = None
    currency: Optional[str] = None
    notifications_enabled: Optional[bool] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class WatchlistCreate(BaseModel):
    name: str
    symbols: List[str] = []


class WatchlistResponse(BaseModel):
    id: int
    name: str
    symbols: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


class BookmarkCreate(BaseModel):
    article_id: Optional[int] = None
    analysis_id: Optional[int] = None
    title: Optional[str] = None
    url: Optional[str] = None
    notes: Optional[str] = None


class BookmarkResponse(BaseModel):
    id: int
    article_id: Optional[int]
    analysis_id: Optional[int]
    title: Optional[str]
    url: Optional[str]
    notes: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
