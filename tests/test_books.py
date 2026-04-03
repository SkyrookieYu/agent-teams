import pytest
from httpx import AsyncClient


SAMPLE_BOOK = {
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925,
}

SAMPLE_BOOK_2 = {
    "title": "1984",
    "author": "George Orwell",
    "isbn": "978-0451524935",
    "published_year": 1949,
}


async def _create_book(client: AsyncClient, book: dict | None = None) -> dict:
    """Helper to create a book and return the response data."""
    resp = await client.post("/books", json=book or SAMPLE_BOOK)
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "ok"
    return body["data"]


# ── POST /books ──────────────────────────────────────────────


async def test_create_book_success(client: AsyncClient):
    data = await _create_book(client)
    assert data["title"] == SAMPLE_BOOK["title"]
    assert data["author"] == SAMPLE_BOOK["author"]
    assert data["isbn"] == SAMPLE_BOOK["isbn"]
    assert data["published_year"] == SAMPLE_BOOK["published_year"]
    assert "id" in data


async def test_create_book_validation_error(client: AsyncClient):
    resp = await client.post("/books", json={"title": "Incomplete"})
    assert resp.status_code == 422


# ── GET /books ───────────────────────────────────────────────


async def test_list_books_empty(client: AsyncClient):
    resp = await client.get("/books")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["data"] == []


async def test_list_books_with_data(client: AsyncClient):
    await _create_book(client, SAMPLE_BOOK)
    await _create_book(client, SAMPLE_BOOK_2)
    resp = await client.get("/books")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert len(body["data"]) == 2


# ── GET /books/{id} ─────────────────────────────────────────


async def test_get_book_success(client: AsyncClient):
    created = await _create_book(client)
    resp = await client.get(f"/books/{created['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["data"]["title"] == SAMPLE_BOOK["title"]


async def test_get_book_not_found(client: AsyncClient):
    resp = await client.get("/books/9999")
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"
    assert "detail" in body


# ── PUT /books/{id} ─────────────────────────────────────────


async def test_update_book_success(client: AsyncClient):
    created = await _create_book(client)
    updated_data = {**SAMPLE_BOOK, "title": "The Great Gatsby (Revised)"}
    resp = await client.put(f"/books/{created['id']}", json=updated_data)
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["data"]["title"] == "The Great Gatsby (Revised)"


async def test_update_book_not_found(client: AsyncClient):
    resp = await client.put("/books/9999", json=SAMPLE_BOOK)
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


# ── DELETE /books/{id} ──────────────────────────────────────


async def test_delete_book_success(client: AsyncClient):
    created = await _create_book(client)
    resp = await client.delete(f"/books/{created['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"

    # Verify it's gone
    resp = await client.get(f"/books/{created['id']}")
    assert resp.status_code == 404


async def test_delete_book_not_found(client: AsyncClient):
    resp = await client.delete("/books/9999")
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


# ── GET /books/top-rated ────────────────────────────────────


async def test_top_rated_books(client: AsyncClient):
    book1 = await _create_book(client, SAMPLE_BOOK)
    book2 = await _create_book(client, SAMPLE_BOOK_2)

    # Add reviews: book1 gets avg 3.0, book2 gets avg 5.0
    await client.post(
        f"/books/{book1['id']}/reviews",
        json={"reviewer_name": "Alice", "rating": 2, "comment": "Okay"},
    )
    await client.post(
        f"/books/{book1['id']}/reviews",
        json={"reviewer_name": "Bob", "rating": 4, "comment": "Good"},
    )
    await client.post(
        f"/books/{book2['id']}/reviews",
        json={"reviewer_name": "Carol", "rating": 5, "comment": "Amazing"},
    )
    await client.post(
        f"/books/{book2['id']}/reviews",
        json={"reviewer_name": "Dave", "rating": 5, "comment": "Perfect"},
    )

    resp = await client.get("/books/top-rated")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    books = body["data"]
    assert len(books) >= 2

    # book2 (avg 5.0) should come before book1 (avg 3.0)
    assert books[0]["average_rating"] >= books[1]["average_rating"]
    assert books[0]["title"] == "1984"
    assert books[0]["review_count"] == 2
    assert books[1]["title"] == "The Great Gatsby"
    assert books[1]["average_rating"] == 3.0
