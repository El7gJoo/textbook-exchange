import os
import tempfile
import pytest

from src.app import create_app


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    os.environ["DATABASE_PATH"] = db_path
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client

    os.close(db_fd)
    if os.path.exists(db_path):
        os.remove(db_path)


def _register_and_login(client, email, name):
    client.post(
        "/register",
        data={"name": name, "email": email, "password": "password123"},
        follow_redirects=True,
    )


def _create_book_and_mark_sold(client, sold=True):
    _register_and_login(client, "seller_rate@example.com", "Seller Rate")
    client.post(
        "/books/new",
        data={
            "title": "Design Patterns",
            "course_code": "SET 312",
            "condition": "Like New",
            "price": "200",
        },
    )
    books = client.get("/search?course_code=SET%20312&format=json").get_json()["books"]
    book_id = books[0]["id"]
    if sold:
        client.post(f"/books/{book_id}/mark-sold")
    client.get("/logout")
    return book_id


def test_rate_seller_after_book_sold(client):
    book_id = _create_book_and_mark_sold(client, sold=True)
    _register_and_login(client, "buyer_rate@example.com", "Buyer Rate")

    res = client.post(
        f"/books/{book_id}/rate",
        data={"rating": "5", "comment": "Great condition and fast meetup"},
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"5.0 / 5" in res.data
    assert b"Great condition and fast meetup" in res.data


def test_cannot_rate_unsold_book(client):
    book_id = _create_book_and_mark_sold(client, sold=False)
    _register_and_login(client, "buyer2@example.com", "Buyer Two")

    res = client.post(
        f"/books/{book_id}/rate",
        data={"rating": "4"},
    )
    assert res.status_code == 400
    assert b"after the book is sold" in res.data


def test_seller_cannot_rate_themselves(client):
    book_id = _create_book_and_mark_sold(client, sold=True)
    client.post(
        "/login",
        data={"email": "seller_rate@example.com", "password": "password123"},
    )
    res = client.post(
        f"/books/{book_id}/rate",
        data={"rating": "5"},
    )
    assert res.status_code == 403


def test_duplicate_rating_by_same_buyer_rejected(client):
    book_id = _create_book_and_mark_sold(client, sold=True)
    _register_and_login(client, "buyer3@example.com", "Buyer Three")

    client.post(f"/books/{book_id}/rate", data={"rating": "5"})
    dup = client.post(f"/books/{book_id}/rate", data={"rating": "4"})
    assert dup.status_code == 400
    assert b"already rated" in dup.data
