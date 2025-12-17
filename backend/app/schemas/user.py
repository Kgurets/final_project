from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    email: EmailStr
    login: str = Field(..., min_length=3, max_length=50)

class UserCreate(UserBase):
    password: str = Field(..., min_length=6)

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    login: Optional[str] = Field(None, min_length=3, max_length=50)
    password: Optional[str] = Field(None, min_length=6)

class User(UserBase):
    id: int
    created_at: datetime
    role: str
    is_active: bool
    
    class Config:
        from_attributes = True  


class UserPublic(UserBase):
    id: int
    created_at: datetime
    role: str
    is_active: bool

    class Config:
        from_attributes = True
