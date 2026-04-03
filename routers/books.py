import sqlite3

from fastapi import APIRouter, HTTPException

from database import get_db
from schemas import BookCreate, BookResponse, EnvelopeResponse, TopRatedBook

router = APIRouter(prefix="/books", tags=["books"])


@router.post("", status_code=201, response_model=EnvelopeResponse)
def create_book(book: BookCreate):
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO books (title, author, isbn, published_year) VALUES (?, ?, ?, ?)",
            (book.title, book.author, book.isbn, book.published_year),
        )
        db.commit()
        row = db.execute("SELECT * FROM books WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return EnvelopeResponse(data=BookResponse(**dict(row)))
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail=f"Book with ISBN '{book.isbn}' already exists")
    finally:
        db.close()


@router.get("/top-rated", response_model=EnvelopeResponse)
def get_top_rated_books():
    db = get_db()
    try:
        rows = db.execute(
            """
            SELECT b.id, b.title, b.author, b.isbn, b.published_year,
                   COALESCE(AVG(r.rating), 0) AS average_rating,
                   COUNT(r.id) AS review_count
            FROM books b
            LEFT JOIN reviews r ON b.id = r.book_id
            GROUP BY b.id
            ORDER BY average_rating DESC
            LIMIT 10
            """
        ).fetchall()
        books = [TopRatedBook(**dict(row)) for row in rows]
        return EnvelopeResponse(data=books)
    finally:
        db.close()


@router.get("", response_model=EnvelopeResponse)
def list_books():
    db = get_db()
    try:
        rows = db.execute("SELECT * FROM books").fetchall()
        books = [BookResponse(**dict(row)) for row in rows]
        return EnvelopeResponse(data=books)
    finally:
        db.close()


@router.get("/{book_id}", response_model=EnvelopeResponse)
def get_book(book_id: int):
    db = get_db()
    try:
        row = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Book not found")
        return EnvelopeResponse(data=BookResponse(**dict(row)))
    finally:
        db.close()


@router.put("/{book_id}", response_model=EnvelopeResponse)
def update_book(book_id: int, book: BookCreate):
    db = get_db()
    try:
        existing = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Book not found")
        db.execute(
            "UPDATE books SET title = ?, author = ?, isbn = ?, published_year = ? WHERE id = ?",
            (book.title, book.author, book.isbn, book.published_year, book_id),
        )
        db.commit()
        row = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        return EnvelopeResponse(data=BookResponse(**dict(row)))
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail=f"Book with ISBN '{book.isbn}' already exists")
    finally:
        db.close()


@router.delete("/{book_id}", response_model=EnvelopeResponse)
def delete_book(book_id: int):
    db = get_db()
    try:
        existing = db.execute("SELECT * FROM books WHERE id = ?", (book_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Book not found")
        db.execute("DELETE FROM books WHERE id = ?", (book_id,))
        db.commit()
        return EnvelopeResponse(data={"message": "Book deleted"})
    finally:
        db.close()
