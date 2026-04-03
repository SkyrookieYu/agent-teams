from fastapi import APIRouter, HTTPException

from database import get_db
from schemas import EnvelopeResponse, ReviewCreate, ReviewResponse

router = APIRouter(tags=["reviews"])


@router.post("/books/{book_id}/reviews", status_code=201, response_model=EnvelopeResponse)
def create_review(book_id: int, review: ReviewCreate):
    db = get_db()
    try:
        book = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        cursor = db.execute(
            "INSERT INTO reviews (book_id, reviewer_name, rating, comment) VALUES (?, ?, ?, ?)",
            (book_id, review.reviewer_name, review.rating, review.comment),
        )
        db.commit()
        row = db.execute("SELECT * FROM reviews WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return EnvelopeResponse(data=ReviewResponse(**dict(row)))
    finally:
        db.close()


@router.get("/books/{book_id}/reviews", response_model=EnvelopeResponse)
def list_reviews(book_id: int):
    db = get_db()
    try:
        book = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")
        rows = db.execute("SELECT * FROM reviews WHERE book_id = ?", (book_id,)).fetchall()
        reviews = [ReviewResponse(**dict(row)) for row in rows]
        return EnvelopeResponse(data=reviews)
    finally:
        db.close()


@router.get("/reviews/{review_id}", response_model=EnvelopeResponse)
def get_review(review_id: int):
    db = get_db()
    try:
        row = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Review not found")
        return EnvelopeResponse(data=ReviewResponse(**dict(row)))
    finally:
        db.close()


@router.put("/reviews/{review_id}", response_model=EnvelopeResponse)
def update_review(review_id: int, review: ReviewCreate):
    db = get_db()
    try:
        existing = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Review not found")
        db.execute(
            "UPDATE reviews SET reviewer_name = ?, rating = ?, comment = ? WHERE id = ?",
            (review.reviewer_name, review.rating, review.comment, review_id),
        )
        db.commit()
        row = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        return EnvelopeResponse(data=ReviewResponse(**dict(row)))
    finally:
        db.close()


@router.delete("/reviews/{review_id}", response_model=EnvelopeResponse)
def delete_review(review_id: int):
    db = get_db()
    try:
        existing = db.execute("SELECT * FROM reviews WHERE id = ?", (review_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Review not found")
        db.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
        db.commit()
        return EnvelopeResponse(data={"message": "Review deleted"})
    finally:
        db.close()
