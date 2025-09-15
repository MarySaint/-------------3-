from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    telegram_id: int
    username: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    notification_preference: str = "telegram"
    email: Optional[str] = None
    phone: Optional[str] = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: int
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True

class PollOptionBase(BaseModel):
    text: str

class PollOptionCreate(PollOptionBase):
    pass

class PollOption(PollOptionBase):
    id: int
    poll_id: int
    likes: int
    dislikes: int

    class Config:
        from_attributes = True

class PollBase(BaseModel):
    question: str
    created_by: int
    options: List[PollOptionCreate]
    expires_at: Optional[datetime] = None
    is_geo: bool = False
    latitude: Optional[str] = None
    longitude: Optional[str] = None
    radius_km: int = 5

class PollCreate(PollBase):
    pass

class Poll(PollBase):
    id: int
    is_active: bool
    created_at: datetime
    options: List[PollOption]

    class Config:
        from_attributes = True

class PollStats(BaseModel):
    id: int
    question: str
    is_active: bool
    created_at: datetime
    options: List[dict]
    chart: Optional[str] = None  # base64 encoded image