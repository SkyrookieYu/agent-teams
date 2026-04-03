import pytest
from httpx import AsyncClient


SAMPLE_BOOK = {
    "title": "Dune",
    "author": "Frank Herbert",
    "isbn": "978-0441013593",
    "published_year": 1965,
}

SAMPLE_REVIEW = {
    "reviewer_name": "Alice",
    "rating": 5,
    "comment": "A masterpiece of science fiction.",
}


async def _create_book(client: AsyncClient) -> dict:
    resp = await client.post("/books", json=SAMPLE_BOOK)
    assert resp.status_code == 201
    return resp.json()["data"]


async def _create_review(client: AsyncClient, book_id: int, review: dict | None = None) -> dict:
    resp = await client.post(f"/books/{book_id}/reviews", json=review or SAMPLE_REVIEW)
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "ok"
    return body["data"]


# ── POST /books/{id}/reviews ────────────────────────────────


async def test_create_review_success(client: AsyncClient):
    book = await _create_book(client)
    data = await _create_review(client, book["id"])
    assert data["reviewer_name"] == SAMPLE_REVIEW["reviewer_name"]
    assert data["rating"] == SAMPLE_REVIEW["rating"]
    assert data["comment"] == SAMPLE_REVIEW["comment"]
    assert data["book_id"] == book["id"]
    assert "id" in data
    assert "created_at" in data


async def test_create_review_book_not_found(client: AsyncClient):
    resp = await client.post("/books/9999/reviews", json=SAMPLE_REVIEW)
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


async def test_create_review_rating_too_low(client: AsyncClient):
    book = await _create_book(client)
    bad_review = {**SAMPLE_REVIEW, "rating": 0}
    resp = await client.post(f"/books/{book['id']}/reviews", json=bad_review)
    assert resp.status_code == 422


async def test_create_review_rating_too_high(client: AsyncClient):
    book = await _create_book(client)
    bad_review = {**SAMPLE_REVIEW, "rating": 6}
    resp = await client.post(f"/books/{book['id']}/reviews", json=bad_review)
    assert resp.status_code == 422


# ── GET /books/{id}/reviews ─────────────────────────────────


async def test_get_reviews_for_book(client: AsyncClient):
    book = await _create_book(client)
    await _create_review(client, book["id"])
    await _create_review(
        client,
        book["id"],
        {"reviewer_name": "Bob", "rating": 3, "comment": "Decent."},
    )

    resp = await client.get(f"/books/{book['id']}/reviews")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert len(body["data"]) == 2


async def test_get_reviews_book_not_found(client: AsyncClient):
    resp = await client.get("/books/9999/reviews")
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


# ── GET /reviews/{id} ───────────────────────────────────────


async def test_get_review_success(client: AsyncClient):
    book = await _create_book(client)
    review = await _create_review(client, book["id"])

    resp = await client.get(f"/reviews/{review['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["data"]["id"] == review["id"]
    assert body["data"]["rating"] == SAMPLE_REVIEW["rating"]


async def test_get_review_not_found(client: AsyncClient):
    resp = await client.get("/reviews/9999")
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


# ── PUT /reviews/{id} ───────────────────────────────────────


async def test_update_review_success(client: AsyncClient):
    book = await _create_book(client)
    review = await _create_review(client, book["id"])

    updated = {**SAMPLE_REVIEW, "rating": 4, "comment": "Still great, but revised."}
    resp = await client.put(f"/reviews/{review['id']}", json=updated)
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["data"]["rating"] == 4
    assert body["data"]["comment"] == "Still great, but revised."


async def test_update_review_not_found(client: AsyncClient):
    resp = await client.put("/reviews/9999", json=SAMPLE_REVIEW)
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"


# ── DELETE /reviews/{id} ────────────────────────────────────


async def test_delete_review_success(client: AsyncClient):
    book = await _create_book(client)
    review = await _create_review(client, book["id"])

    resp = await client.delete(f"/reviews/{review['id']}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"

    # Verify it's gone
    resp = await client.get(f"/reviews/{review['id']}")
    assert resp.status_code == 404


async def test_delete_review_not_found(client: AsyncClient):
    resp = await client.delete("/reviews/9999")
    assert resp.status_code == 404
    body = resp.json()
    assert body["status"] == "error"
