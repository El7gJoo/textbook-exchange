from src.app import create_app
from src.db import get_connection, init_db


def _setup_client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_mark_sold.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    init_db()
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def _create_user_and_book():
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Seller Sam", "sam@uni.edu", "hashed"),
    )
    conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        ("Buyer Bob", "bob@uni.edu", "hashed"),
    )
    seller_id = conn.execute(
        "SELECT id FROM users WHERE email = ?", ("sam@uni.edu",)
    ).fetchone()["id"]
    buyer_id = conn.execute(
        "SELECT id FROM users WHERE email = ?", ("bob@uni.edu",)
    ).fetchone()["id"]
    conn.execute(
        "INSERT INTO books (title, course_code, condition, price, seller_id) "
        "VALUES (?, ?, ?, ?, ?)",
        ("Clean Code", "CS401", "Good", 250.0, seller_id),
    )
    book_id = conn.execute("SELECT id FROM books").fetchone()["id"]
    conn.commit()
    conn.close()
    return seller_id, buyer_id, book_id


def test_seller_can_mark_book_as_sold(tmp_path, monkeypatch):
    client = _setup_client(tmp_path, monkeypatch)
    seller_id, _, book_id = _create_user_and_book()

    with client.session_transaction() as sess:
        sess["user_id"] = seller_id

    resp = client.post(f"/books/{book_id}/mark-sold", follow_redirects=True)
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Sold" in html
    assert "Mark as Sold" not in html


def test_non_seller_cannot_mark_book_as_sold(tmp_path, monkeypatch):
    client = _setup_client(tmp_path, monkeypatch)
    _, buyer_id, book_id = _create_user_and_book()

    with client.session_transaction() as sess:
        sess["user_id"] = buyer_id

    resp = client.post(f"/books/{book_id}/mark-sold")
    assert resp.status_code == 403
    assert "Only the seller can mark this book as sold." in resp.get_data(as_text=True)


def test_unauthenticated_user_cannot_mark_book_as_sold(tmp_path, monkeypatch):
    client = _setup_client(tmp_path, monkeypatch)
    _, _, book_id = _create_user_and_book()

    resp = client.post(f"/books/{book_id}/mark-sold")
    assert resp.status_code == 401
    assert "Please log in first." in resp.get_data(as_text=True)
