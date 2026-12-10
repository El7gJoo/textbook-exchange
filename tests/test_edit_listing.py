import pytest

from src.app import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_edit_listing.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _register_and_login(client, name, email, password="password123"):
    client.post(
        "/register",
        data={
            "name": name,
            "email": email,
            "password": password,
        },
        follow_redirects=True,
    )
    client.post(
        "/login",
        data={
            "email": email,
            "password": password,
        },
        follow_redirects=True,
    )


def _create_book(
    client, title="Algorithms", course_code="CS201", condition="Good", price="150"
):
    return client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": condition,
            "price": price,
            "image_url": "https://example.com/book.jpg",
        },
        follow_redirects=False,
    )


def test_edit_listing_owner_success_json(client):
    _register_and_login(client, "Owner User", "owner@ecu.edu.eg")
    create_res = _create_book(client)
    book_id = create_res.get_json()["id"] if create_res.is_json else 1

    response = client.post(
        f"/books/{book_id}/edit",
        json={
            "title": "Algorithms Updated",
            "course_code": "CS202",
            "condition": "Like New",
            "price": "200",
        },
    )

    assert response.status_code in (200, 302)
    conn = get_connection()
    row = conn.execute(
        "SELECT title, course_code, condition, price FROM books WHERE id = ?",
                       (book_id,)).fetchone()
    conn.close()
    assert row is not None
    assert row["title"] == "Algorithms Updated"
    assert float(row["price"]) == 200.0


def test_edit_listing_non_owner_forbidden(client):
    _register_and_login(client, "Owner User", "owner2@ecu.edu.eg")
    _create_book(client)

    # Logout or switch to another user
    client.get("/logout", follow_redirects=True)
    _register_and_login(client, "Other User", "other@ecu.edu.eg")

    response = client.post(
        "/books/1/edit",
        json={"title": "Hacked Title", "price": "10"},
    )

    assert response.status_code == 403


def test_edit_listing_invalid_price_returns_400(client):
    _register_and_login(client, "Owner User", "owner3@ecu.edu.eg")
    _create_book(client)

    response = client.post(
        "/books/1/edit",
        json={"price": "-50"},
    )

    assert response.status_code == 400


def test_edit_listing_nonexistent_book_returns_404(client):
    _register_and_login(client, "Owner User", "owner4@ecu.edu.eg")

    response = client.post(
        "/books/9999/edit",
        json={"title": "Missing Book"},
    )

    assert response.status_code == 404
