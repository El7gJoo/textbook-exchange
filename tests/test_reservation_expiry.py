from datetime import datetime, timedelta, timezone

from src.app import create_app
from src.db import expire_stale_reservations, get_connection


def _seed_user_and_book(conn):
    conn.execute(
        "INSERT INTO users (name, email, password_hash) "
        "VALUES ('Seller', 'seller@ecu.edu.eg', 'hash1')"
    )
    conn.execute(
        "INSERT INTO users (name, email, password_hash) "
        "VALUES ('Buyer', 'buyer@ecu.edu.eg', 'hash2')"
    )
    seller_id = conn.execute(
        "SELECT id FROM users WHERE email = 'seller@ecu.edu.eg'"
    ).fetchone()["id"]
    buyer_id = conn.execute(
        "SELECT id FROM users WHERE email = 'buyer@ecu.edu.eg'"
    ).fetchone()["id"]

    conn.execute(
        "INSERT INTO books "
        "(title, course_code, condition, price, seller_id, status) "
        "VALUES ('Clean Code', 'CS301', 'Good', 250.0, ?, 'reserved')",
        (seller_id,),
    )
    book_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    return seller_id, buyer_id, book_id


def test_reservation_expires_after_48_hours(tmp_path, monkeypatch):
    db_file = tmp_path / "test_expiry.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    create_app()

    conn = get_connection()
    _, buyer_id, book_id = _seed_user_and_book(conn)

    base_time = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    conn.execute(
        "INSERT INTO reservations (book_id, buyer_id, status, created_at) "
        "VALUES (?, ?, 'active', ?)",
        (book_id, buyer_id, base_time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()

    after_49h = base_time + timedelta(hours=49)
    expired_count = expire_stale_reservations(now=after_49h)

    assert expired_count == 1

    conn = get_connection()
    book = conn.execute("SELECT status FROM books WHERE id = ?", (book_id,)).fetchone()
    res = conn.execute(
        "SELECT status FROM reservations WHERE book_id = ?", (book_id,)
    ).fetchone()
    conn.close()

    assert book["status"] == "available"
    assert res["status"] == "expired"


def test_reservation_stays_active_before_48_hours(tmp_path, monkeypatch):
    db_file = tmp_path / "test_not_expired.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    create_app()

    conn = get_connection()
    _, buyer_id, book_id = _seed_user_and_book(conn)

    base_time = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    conn.execute(
        "INSERT INTO reservations (book_id, buyer_id, status, created_at) "
        "VALUES (?, ?, 'active', ?)",
        (book_id, buyer_id, base_time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()

    after_47h = base_time + timedelta(hours=47, minutes=59)
    expired_count = expire_stale_reservations(now=after_47h)

    assert expired_count == 0

    conn = get_connection()
    book = conn.execute("SELECT status FROM books WHERE id = ?", (book_id,)).fetchone()
    res = conn.execute(
        "SELECT status FROM reservations WHERE book_id = ?", (book_id,)
    ).fetchone()
    conn.close()

    assert book["status"] == "reserved"
    assert res["status"] == "active"


def test_sold_book_does_not_revert_to_available_after_48_hours(tmp_path, monkeypatch):
    db_file = tmp_path / "test_sold_safe.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    client = app.test_client()

    conn = get_connection()
    seller_id, buyer_id, book_id = _seed_user_and_book(conn)
    base_time = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc)
    conn.execute(
        "INSERT INTO reservations (book_id, buyer_id, status, created_at) "
        "VALUES (?, ?, 'active', ?)",
        (book_id, buyer_id, base_time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()

    with client.session_transaction() as sess:
        sess["user_id"] = seller_id

    resp = client.post(f"/books/{book_id}/mark-sold")
    assert resp.status_code == 302

    after_60h = base_time + timedelta(hours=60)
    expire_stale_reservations(now=after_60h)

    conn = get_connection()
    book = conn.execute("SELECT status FROM books WHERE id = ?", (book_id,)).fetchone()
    conn.close()

    assert book["status"] == "sold"
