import pytest

from src.app import create_app
from src.db import filter_books_by_price, get_connection, init_db


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_filter_price.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    init_db()
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _insert_book(title, course_code, condition, price, status="available"):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, status)
        VALUES (?, ?, ?, ?, ?)
        """,
        (title, course_code, condition, price, status),
    )
    conn.commit()
    conn.close()


def test_filter_books_by_price_range(client):
    _insert_book("Book A", "CS101", "Good", 100.0, "available")
    _insert_book("Book B", "CS102", "New", 250.0, "available")
    _insert_book("Book C", "CS103", "Fair", 500.0, "available")
    _insert_book("Book D", "CS104", "Good", 200.0, "reserved")

    results = filter_books_by_price(min_price=100, max_price=300)
    titles = [book["title"] for book in results]

    assert "Book A" in titles
    assert "Book B" in titles
    assert "Book C" not in titles
    assert "Book D" not in titles


def test_filter_books_by_price_invalid_range_raises(client):
    with pytest.raises(ValueError):
        filter_books_by_price(min_price=400, max_price=100)


def test_filter_price_route_json(client):
    _insert_book("Algorithms", "CS201", "Good", 150.0, "available")
    _insert_book("Networks", "CS301", "New", 450.0, "available")

    resp = client.get("/filter/price?min_price=100&max_price=200&format=json")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Algorithms"
