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


def _register_and_login(client, email="student@example.com", name="Student"):
    client.post(
        "/register",
        data={"name": name, "email": email, "password": "password123"},
        follow_redirects=True,
    )


def test_wishlist_requires_login(client):
    res = client.get("/wishlist")
    assert res.status_code == 401


def test_add_view_and_remove_wishlist_item(client):
    _register_and_login(client)

    add_res = client.post(
        "/wishlist",
        data={"course_code": "set 312", "book_title": "Clean Architecture"},
        follow_redirects=True,
    )
    assert add_res.status_code == 200
    assert b"SET 312" in add_res.data
    assert b"Clean Architecture" in add_res.data

    json_res = client.get("/wishlist?format=json")
    items = json_res.get_json()["items"]
    assert len(items) == 1
    item_id = items[0]["id"]

    del_res = client.post(
        f"/wishlist/{item_id}/delete",
        follow_redirects=True,
    )
    assert del_res.status_code == 200
    assert b"Your wish list is empty." in del_res.data


def test_duplicate_wishlist_item_rejected(client):
    _register_and_login(client)
    client.post(
        "/wishlist",
        data={"course_code": "CS101", "book_title": "Intro to CS"},
    )
    dup_res = client.post(
        "/wishlist",
        data={"course_code": "cs101", "book_title": "intro to cs"},
    )
    assert dup_res.status_code == 200
    assert b"already in your wish list" in dup_res.data


def test_wishlist_shows_matching_available_books_count(client):
    _register_and_login(client, email="seller@example.com", name="Seller")
    client.post(
        "/books/new",
        data={
            "title": "Agile Software Development",
            "course_code": "SET 312",
            "condition": "Good",
            "price": "150",
        },
    )
    client.get("/logout")

    _register_and_login(client, email="buyer@example.com", name="Buyer")
    client.post("/wishlist", data={"course_code": "SET 312"})

    json_res = client.get("/wishlist?format=json")
    items = json_res.get_json()["items"]
    assert len(items) == 1
    assert items[0]["available_matches"] == 1
