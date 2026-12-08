import pytest
from src.app import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_reserved.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _register(client, name, email, password="password123"):
    client.post(
        "/register",
        data={"name": name, "email": email, "password": password},
        follow_redirects=True,
    )
    client.get("/logout", follow_redirects=True)


def _login(client, email, password="password123"):
    return client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def test_my_reserved_books_requires_login(client):
    response = client.get("/my-reserved-books")
    assert response.status_code == 401


def test_seller_sees_buyer_who_reserved_book(client):
    _register(client, "Seller Ziad", "seller@ecu.edu.eg")
    _register(client, "Buyer Omar", "buyer@ecu.edu.eg")

    conn = get_connection()
    seller_id = conn.execute(
        "SELECT id FROM users WHERE email = ?", ("seller@ecu.edu.eg",)
    ).fetchone()["id"]
    buyer_id = conn.execute(
        "SELECT id FROM users WHERE email = ?", ("buyer@ecu.edu.eg",)
    ).fetchone()["id"]
    cursor = conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, seller_id)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            "Database Systems",
            "CS305",
            "Good",
            200.0,
            "https://example.com/db.jpg",
            seller_id,
        ),
    )
    book_id = cursor.lastrowid
    conn.execute(
        """
        INSERT INTO reservations (book_id, buyer_id, meeting_point, status)
        VALUES (?, ?, ?, ?)
        """,
        (book_id, buyer_id, "Main Library", "active"),
    )
    conn.commit()
    conn.close()

    _login(client, "seller@ecu.edu.eg")
    response = client.get("/my-reserved-books")
    assert response.status_code == 200
    assert b"Database Systems" in response.data
    assert b"Buyer Omar" in response.data
    assert b"buyer@ecu.edu.eg" in response.data
