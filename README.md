# Book Review API

A RESTful API for managing books and their reviews, built with FastAPI, SQLite, and Pydantic v2.

## Tech Stack

- **FastAPI** -- high-performance async web framework
- **SQLite** -- lightweight embedded database
- **Pydantic v2** -- data validation and serialization
- **Uvicorn** -- ASGI server

## Setup

### Local Development

1. Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the server:

```bash
uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.

### Docker

1. Build and start the container:

```bash
docker compose up --build
```

2. Or build the image manually:

```bash
docker build -t book-review-api .
docker run -p 8000:8000 -v ./data:/app/data -e DATABASE_URL=data/books.db book-review-api
```

The SQLite database is persisted in the `./data` directory via a volume mount.

## API Endpoints

All responses use an envelope format:

```json
{
  "status": "ok",
  "data": { ... }
}
```

Error responses:

```json
{
  "status": "error",
  "detail": "Error message here"
}
```

### Health Check

**GET /health**

```bash
curl http://localhost:8000/health
```

```json
{
  "status": "ok",
  "data": {
    "message": "healthy"
  }
}
```

### Books

#### Create a book

**POST /books**

```bash
curl -X POST http://localhost:8000/books \
  -H "Content-Type: application/json" \
  -d '{
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925
  }'
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925
  }
}
```

#### List all books

**GET /books**

```bash
curl http://localhost:8000/books
```

```json
{
  "status": "ok",
  "data": [
    {
      "id": 1,
      "title": "The Great Gatsby",
      "author": "F. Scott Fitzgerald",
      "isbn": "978-0743273565",
      "published_year": 1925
    }
  ]
}
```

#### Get a book by ID

**GET /books/{book_id}**

```bash
curl http://localhost:8000/books/1
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "title": "The Great Gatsby",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925
  }
}
```

#### Update a book

**PUT /books/{book_id}**

```bash
curl -X PUT http://localhost:8000/books/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "The Great Gatsby (Revised)",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925
  }'
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "title": "The Great Gatsby (Revised)",
    "author": "F. Scott Fitzgerald",
    "isbn": "978-0743273565",
    "published_year": 1925
  }
}
```

#### Delete a book

**DELETE /books/{book_id}**

```bash
curl -X DELETE http://localhost:8000/books/1
```

```json
{
  "status": "ok",
  "data": {
    "message": "Book deleted"
  }
}
```

#### Get top-rated books

**GET /books/top-rated**

```bash
curl http://localhost:8000/books/top-rated
```

```json
{
  "status": "ok",
  "data": [
    {
      "id": 1,
      "title": "The Great Gatsby",
      "author": "F. Scott Fitzgerald",
      "isbn": "978-0743273565",
      "published_year": 1925,
      "average_rating": 4.5,
      "review_count": 2
    }
  ]
}
```

### Reviews

#### Create a review

**POST /books/{book_id}/reviews**

```bash
curl -X POST http://localhost:8000/books/1/reviews \
  -H "Content-Type: application/json" \
  -d '{
    "reviewer_name": "Alice",
    "rating": 5,
    "comment": "A masterpiece of American literature."
  }'
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "book_id": 1,
    "reviewer_name": "Alice",
    "rating": 5,
    "comment": "A masterpiece of American literature.",
    "created_at": "2026-04-03T12:00:00"
  }
}
```

#### List reviews for a book

**GET /books/{book_id}/reviews**

```bash
curl http://localhost:8000/books/1/reviews
```

```json
{
  "status": "ok",
  "data": [
    {
      "id": 1,
      "book_id": 1,
      "reviewer_name": "Alice",
      "rating": 5,
      "comment": "A masterpiece of American literature.",
      "created_at": "2026-04-03T12:00:00"
    }
  ]
}
```

#### Get a review by ID

**GET /reviews/{review_id}**

```bash
curl http://localhost:8000/reviews/1
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "book_id": 1,
    "reviewer_name": "Alice",
    "rating": 5,
    "comment": "A masterpiece of American literature.",
    "created_at": "2026-04-03T12:00:00"
  }
}
```

#### Update a review

**PUT /reviews/{review_id}**

```bash
curl -X PUT http://localhost:8000/reviews/1 \
  -H "Content-Type: application/json" \
  -d '{
    "reviewer_name": "Alice",
    "rating": 4,
    "comment": "A classic, though the ending felt abrupt."
  }'
```

```json
{
  "status": "ok",
  "data": {
    "id": 1,
    "book_id": 1,
    "reviewer_name": "Alice",
    "rating": 4,
    "comment": "A classic, though the ending felt abrupt.",
    "created_at": "2026-04-03T12:00:00"
  }
}
```

#### Delete a review

**DELETE /reviews/{review_id}**

```bash
curl -X DELETE http://localhost:8000/reviews/1
```

```json
{
  "status": "ok",
  "data": {
    "message": "Review deleted"
  }
}
```

## Response Format

### Success

All successful responses are wrapped in an envelope:

| Field    | Type   | Description                          |
|----------|--------|--------------------------------------|
| `status` | string | Always `"ok"` for success            |
| `data`   | any    | The response payload (object or list)|

### Errors

| Field    | Type   | Description                     |
|----------|--------|---------------------------------|
| `status` | string | Always `"error"` for failures   |
| `detail` | string | Human-readable error description|

Common HTTP status codes:

- **400** -- Bad request (e.g., duplicate ISBN)
- **404** -- Resource not found
- **422** -- Validation error (invalid request body)
- **500** -- Internal server error
