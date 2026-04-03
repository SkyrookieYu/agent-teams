import os
from collections.abc import AsyncGenerator

import pytest
from httpx import ASGITransport, AsyncClient

# Use a separate test database
os.environ["DATABASE_URL"] = "test_books.db"

from database import init_db  # noqa: E402


@pytest.fixture(autouse=True)
def setup_database():
    """Create a fresh database for each test and clean up afterwards."""
    # Remove stale test db if present
    if os.path.exists("test_books.db"):
        os.remove("test_books.db")
    init_db()
    yield
    if os.path.exists("test_books.db"):
        os.remove("test_books.db")


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    from main import app  # import inside fixture so DATABASE_URL is set first

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
