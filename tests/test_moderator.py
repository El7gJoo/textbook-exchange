from werkzeug.security import generate_password_hash
from src.app import create_app
from src.db import get_connection


def _setup_app(tmp_path, monkeypatch):
    db_path = tmp_path / "test_moderator.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    app = create_app()
    app.config["TESTING"] = True
    return app


def _create_user(name, email, password, role="student"):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO users (name, email, password_hash, role) " "VALUES (?, ?, ?, ?)",
        (name, email, generate_password_hash(password), role),
    )
    user_id = cur.lastrowid
    conn.commit()
    conn.close()
    return user_id


def _create_book(title, seller_id):
    conn = get_connection()
    cur = conn.execute(
        """
        INSERT INTO books (
            title, course_code, condition, price,
            image_url, seller_id, status
        )
        VALUES (?, ?, ?, ?, ?, ?, 'available')
        """,
        (title, "CS401", "Good", 200.0, None, seller_id),
    )
    book_id = cur.lastrowid
    conn.commit()
    conn.close()
    return book_id


def test_moderator_can_delete_violating_listing(tmp_path, monkeypatch):
    app = _setup_app(tmp_path, monkeypatch)
    seller_id = _create_user("Seller Sam", "seller@uni.edu", "pass1234", "student")
    _create_user("Mod Youssef", "mod@uni.edu", "pass1234", "moderator")
    book_id = _create_book("Spam Listing Book", seller_id)

    client = app.test_client()
    client.post(
        "/login",
        data={"email": "mod@uni.edu", "password": "pass1234"},
    )

    detail_res = client.get(f"/books/{book_id}")
    assert detail_res.status_code == 200
    assert b"Delete Listing" in detail_res.data

    del_res = client.post(f"/books/{book_id}/delete", follow_redirects=False)
    assert del_res.status_code == 302

    conn = get_connection()
    row = conn.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    assert row is None


def test_non_moderator_cannot_delete_listing(tmp_path, monkeypatch):
    app = _setup_app(tmp_path, monkeypatch)
    seller_id = _create_user("Seller Sam", "seller@uni.edu", "pass1234", "student")
    _create_user("Student Ali", "ali@uni.edu", "pass1234", "student")
    book_id = _create_book("Valid Algorithms Book", seller_id)

    client = app.test_client()
    client.post(
        "/login",
        data={"email": "ali@uni.edu", "password": "pass1234"},
    )

    detail_res = client.get(f"/books/{book_id}")
    assert b"Delete Listing" not in detail_res.data

    del_res = client.post(f"/books/{book_id}/delete")
    assert del_res.status_code == 403

    conn = get_connection()
    row = conn.execute("SELECT id FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()
    assert row is not None


def test_unauthenticated_user_cannot_delete_listing(tmp_path, monkeypatch):
    app = _setup_app(tmp_path, monkeypatch)
    seller_id = _create_user("Seller Sam", "seller@uni.edu", "pass1234", "student")
    book_id = _create_book("Physics 101", seller_id)

    client = app.test_client()
    del_res = client.post(f"/books/{book_id}/delete")
    assert del_res.status_code == 401


def test_moderator_deleting_nonexistent_book_returns_404(tmp_path, monkeypatch):
    app = _setup_app(tmp_path, monkeypatch)
    _create_user("Mod Youssef", "mod@uni.edu", "pass1234", "moderator")

    client = app.test_client()
    client.post(
        "/login",
        data={"email": "mod@uni.edu", "password": "pass1234"},
    )

    del_res = client.post("/books/99999/delete")
    assert del_res.status_code == 404
