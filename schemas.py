from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    title: str
    author: str
    isbn: str
    published_year: int


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    published_year: int


class ReviewCreate(BaseModel):
    reviewer_name: str
    rating: int = Field(ge=1, le=5)
    comment: str


class ReviewResponse(BaseModel):
    id: int
    book_id: int
    reviewer_name: str
    rating: int
    comment: str
    created_at: datetime


class TopRatedBook(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    published_year: int
    average_rating: float
    review_count: int


class EnvelopeResponse(BaseModel):
    status: str = "ok"
    data: Any = None


class ErrorResponse(BaseModel):
    status: str = "error"
    detail: str
