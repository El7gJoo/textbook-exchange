import pytest
from src.app import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_search_title.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_search_books_by_title_partial_and_case_insensitive(client):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, 'available')
        """,
        ("Operating System Concepts", "CS301", "Good", 150.0, ""),
    )
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, 'reserved')
        """,
        ("Operating System Lab", "CS302", "Fair", 100.0, ""),
    )
    conn.commit()
    conn.close()

    res = client.get("/search/title?title=operating&format=json")
    assert res.status_code == 200
    data = res.get_json()
    assert len(data["books"]) == 1
    assert data["books"][0]["title"] == "Operating System Concepts"


def test_search_books_by_title_empty_returns_empty_list(client):
    res = client.get("/search/title?title=&format=json")
    assert res.status_code == 200
    assert res.get_json()["books"] == []
