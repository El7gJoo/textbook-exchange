import pytest
from src.app import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_filter_condition.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_filter_books_by_condition_returns_only_matching_available(client):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, 'available')
        """,
        ("Clean Code", "SE301", "Like New", 180.0, ""),
    )
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, 'available')
        """,
        ("Design Patterns", "SE302", "Fair", 120.0, ""),
    )
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, 'reserved')
        """,
        ("Refactoring", "SE303", "Like New", 160.0, ""),
    )
    conn.commit()
    conn.close()

    res = client.get("/filter/condition?condition=like%20new&format=json")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Clean Code"


def test_filter_books_by_condition_empty_returns_empty_list(client):
    res = client.get("/filter/condition?condition=&format=json")
    assert res.status_code == 200
    assert res.get_json()["books"] == []
