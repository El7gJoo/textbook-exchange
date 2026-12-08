import pytest
from src.app import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_textbook.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _register_and_login(client):
    client.post(
        "/register",
        data={
            "name": "Ziad Sherif",
            "email": "ziad@ecu.edu.eg",
            "password": "password123",
        },
        follow_redirects=True,
    )


def test_list_book_requires_login(client):
    response = client.post(
        "/books/new",
        data={
            "title": "Operating Systems",
            "course_code": "CS301",
            "condition": "Good",
            "price": "250",
            "image_url": "https://example.com/os.jpg",
        },
    )
    assert response.status_code == 401


def test_list_book_success(client):
    _register_and_login(client)
    response = client.post(
        "/books/new",
        data={
            "title": "Operating Systems",
            "course_code": "cs301",
            "condition": "Good",
            "price": "250",
            "image_url": "https://example.com/os.jpg",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200

    conn = get_connection()
    book = conn.execute(
        "SELECT title, course_code, condition, price, image_url, status FROM books"
    ).fetchone()
    conn.close()

    assert book is not None
    assert book["title"] == "Operating Systems"
    assert book["course_code"] == "CS301"
    assert book["condition"] == "Good"
    assert book["price"] == 250.0
    assert book["image_url"] == "https://example.com/os.jpg"
    assert book["status"] == "available"


def test_list_book_missing_field(client):
    _register_and_login(client)
    response = client.post(
        "/books/new",
        data={
            "title": "Operating Systems",
            "course_code": "",
            "condition": "Good",
            "price": "250",
            "image_url": "https://example.com/os.jpg",
        },
    )
    assert response.status_code == 400
    assert b"required" in response.data


def test_list_book_invalid_price(client):
    _register_and_login(client)
    response = client.post(
        "/books/new",
        data={
            "title": "Operating Systems",
            "course_code": "CS301",
            "condition": "Good",
            "price": "-50",
            "image_url": "https://example.com/os.jpg",
        },
    )
    assert response.status_code == 400
    assert b"greater than 0" in response.data
