import os
import tempfile

from src.app import create_app
from src.db import get_connection


def _make_client():
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    os.environ["DATABASE_PATH"] = db_path
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client(), db_path


def _register_and_login(client, name, email, password="password123"):
    client.post(
        "/register",
        data={"name": name, "email": email, "password": password},
        follow_redirects=True,
    )
    client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def _create_book(
    client,
    title="Algorithms",
    course_code="CS301",
    condition="Good",
    price="150",
):
    client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": condition,
            "price": price,
            "image_url": "",
        },
        follow_redirects=False,
    )
    conn = get_connection()
    row = conn.execute("SELECT id FROM books ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return row["id"]


def test_seller_can_delete_own_listing():
    client, db_path = _make_client()
    try:
        _register_and_login(client, "Seller A", "seller_a@ecu.edu.eg")
        book_id = _create_book(client)

        res = client.post(f"/books/{book_id}/delete?format=json")
        assert res.status_code == 200
        assert res.get_json()["deleted"] is True

        conn = get_connection()
        row = conn.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
        conn.close()
        assert row is None
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


def test_non_owner_cannot_delete_listing_returns_403():
    client, db_path = _make_client()
    try:
        _register_and_login(client, "Owner", "owner_del@ecu.edu.eg")
        book_id = _create_book(client)
        client.get("/logout", follow_redirects=True)

        _register_and_login(client, "Other User", "other_del@ecu.edu.eg")
        res = client.post(f"/books/{book_id}/delete?format=json")
        assert res.status_code == 403
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


def test_delete_nonexistent_book_returns_404():
    client, db_path = _make_client()
    try:
        _register_and_login(client, "User", "user_404@ecu.edu.eg")
        res = client.post("/books/99999/delete?format=json")
        assert res.status_code == 404
    finally:
        if os.path.exists(db_path):
            os.remove(db_path)
