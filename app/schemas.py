# app/schemas.py

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CreateAdvRequest(BaseModel):
    title: str
    description: str
    price: float
    author: str

class CreateAdvResponse(BaseModel):
    id: int

class GetAdvResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    price: Optional[float] = None
    author: Optional[str] = None
    created_date: Optional[datetime] = None

class UpdateAdvRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    author: Optional[str] = None

class UpdateAdvResponse(BaseModel):
    id: int
    title: str
    description: str
    price: float
    author: str
    created_date: Optional[datetime] = None

class OKResponse(BaseModel):
    status: str = "ok"