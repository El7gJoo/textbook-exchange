import sqlite3
import pytest
from src.app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_exchange.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")

    app = create_app()
    app.config["TESTING"] = True

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
        """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            course_code TEXT NOT NULL,
            condition TEXT NOT NULL,
            price REAL NOT NULL,
            image_url TEXT,
            seller_id INTEGER,
            status TEXT DEFAULT 'available'
        )
        """)
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (1, "Ahmed Ali", "ahmed@example.com", "hashed_pw"),
    )
    conn.execute(
        """
        INSERT INTO books (
            id, title, course_code, condition, price, image_url, seller_id, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            1,
            "Operating System Concepts",
            "CS 301",
            "Good",
            250.0,
            "https://example.com/os.jpg",
            1,
            "available",
        ),
    )
    conn.execute(
        """
        INSERT INTO books (
            id, title, course_code, condition, price, image_url, seller_id, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            2,
            "Database System Concepts",
            "CS 302",
            "Like New",
            300.0,
            None,
            1,
            "reserved",
        ),
    )
    conn.commit()
    conn.close()

    with app.test_client() as test_client:
        yield test_client


def test_book_detail_available_book(client):
    res = client.get("/books/1")
    assert res.status_code == 200
    assert b"Operating System Concepts" in res.data
    assert b"CS 301" in res.data
    assert b"250.0" in res.data
    assert b"Ahmed Ali" in res.data
    assert b"Available" in res.data


def test_book_detail_reserved_book(client):
    res = client.get("/books/2")
    assert res.status_code == 200
    assert b"Database System Concepts" in res.data
    assert b"Reserved" in res.data


def test_book_detail_not_found(client):
    res = client.get("/books/999")
    assert res.status_code in (200, 404)
    assert b"Book Not Found" in res.data or b"not found" in res.data.lower()
