import sqlite3
import pytest
from src.app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_reserve.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    monkeypatch.setenv("SECRET_KEY", "test-secret-key")

    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        test_client.post(
            "/register",
            data={
                "name": "Seller User",
                "email": "seller@example.com",
                "password": "password123",
            },
        )
        test_client.post(
            "/books/new",
            data={
                "title": "Clean Code",
                "course_code": "CS 312",
                "condition": "Good",
                "price": "200",
            },
        )
        test_client.get("/logout")
        test_client.db_path = db_path
        yield test_client


def _login(client, email, password="password123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_reserve_requires_login(client):
    res = client.post("/books/1/reserve")
    assert res.status_code == 401
    assert b"Please log in to reserve a book." in res.data


def test_logged_in_buyer_can_reserve_available_book(client):
    client.post(
        "/register",
        data={
            "name": "Buyer One",
            "email": "buyer1@example.com",
            "password": "password123",
        },
    )
    res = client.post("/books/1/reserve")
    assert res.status_code == 200
    assert b"Book reserved successfully." in res.data
    assert b"Reserved" in res.data

    conn = sqlite3.connect(client.db_path)
    conn.row_factory = sqlite3.Row
    book = conn.execute("SELECT status FROM books WHERE id = 1").fetchone()
    reservation = conn.execute(
        "SELECT * FROM reservations WHERE book_id = 1"
    ).fetchone()
    conn.close()

    assert book["status"] == "reserved"
    assert reservation is not None
    assert reservation["status"] == "active"


def test_reserving_already_reserved_book_is_rejected(client):
    client.post(
        "/register",
        data={
            "name": "Buyer One",
            "email": "buyer1@example.com",
            "password": "password123",
        },
    )
    first_res = client.post("/books/1/reserve")
    assert first_res.status_code == 200
    client.get("/logout")

    client.post(
        "/register",
        data={
            "name": "Buyer Two",
            "email": "buyer2@example.com",
            "password": "password123",
        },
    )
    second_res = client.post("/books/1/reserve")
    assert second_res.status_code == 400
    assert b"This book is already reserved." in second_res.data

    conn = sqlite3.connect(client.db_path)
    count = conn.execute(
        "SELECT COUNT(*) FROM reservations WHERE book_id = 1 AND status = 'active'"
    ).fetchone()[0]
    conn.close()
    assert count == 1


def test_seller_cannot_reserve_own_book(client):
    _login(client, "seller@example.com")
    res = client.post("/books/1/reserve")
    assert res.status_code == 400
    assert b"You cannot reserve your own book." in res.data


def test_reserve_nonexistent_book_returns_404(client):
    _login(client, "seller@example.com")
    res = client.post("/books/999/reserve")
    assert res.status_code == 404
