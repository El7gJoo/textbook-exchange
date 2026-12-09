import pytest
from werkzeug.security import generate_password_hash

from src.app import create_app
from src.db import cancel_reservation, get_connection, init_db


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_path = tmp_path / "test_cancel_reservation.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    init_db()
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def _seed_reservation():
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (1, "Seller", "seller@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (2, "Buyer One", "buyer1@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (3, "Buyer Two", "buyer2@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        """
        INSERT INTO books (id, title, course_code, condition, price, seller_id, status)
        VALUES (10, 'Operating Systems', 'CS301', 'Good', 250.0, 1, 'reserved')
        """
    )
    conn.execute(
        """
        INSERT INTO reservations (id, book_id, buyer_id, status)
        VALUES (100, 10, 2, 'active')
        """
    )
    conn.commit()
    conn.close()


def test_buyer_cancels_own_reservation_restores_book_availability(client):
    _seed_reservation()
    with client.session_transaction() as sess:
        sess["user_id"] = 2

    resp = client.post("/reservations/100/cancel?format=json")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["cancelled"] is True
    assert data["reservation"]["status"] == "cancelled"

    conn = get_connection()
    book = conn.execute("SELECT status FROM books WHERE id = 10").fetchone()
    conn.close()
    assert book["status"] == "available"


def test_other_user_cannot_cancel_reservation(client):
    _seed_reservation()
    with client.session_transaction() as sess:
        sess["user_id"] = 3

    resp = client.post("/reservations/100/cancel?format=json")
    assert resp.status_code == 403


def test_cancel_non_active_reservation_fails(client):
    _seed_reservation()
    cancel_reservation(reservation_id=100, buyer_id=2)

    with client.session_transaction() as sess:
        sess["user_id"] = 2

    resp = client.post("/reservations/100/cancel?format=json")
    assert resp.status_code == 400


def test_cancel_reservation_requires_login(client):
    _seed_reservation()
    resp = client.post("/reservations/100/cancel?format=json")
    assert resp.status_code == 401
