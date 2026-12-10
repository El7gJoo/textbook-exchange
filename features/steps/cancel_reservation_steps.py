import os
import tempfile
from behave import given, then, when
from werkzeug.security import generate_password_hash

from src.app import create_app
from src.db import get_connection, init_db


@given("a buyer has an active reservation on a textbook")
def step_given_active_reservation(context):
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    os.environ["DATABASE_PATH"] = db_path
    context.cancel_db_path = db_path
    init_db()

    app = create_app()
    app.config["TESTING"] = True
    context.client = app.test_client()

    conn = get_connection()
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (1, "Seller", "seller_bdd@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (2, "Buyer", "buyer_bdd@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
        (3, "Intruder", "other_bdd@ecu.edu.eg", generate_password_hash("pass123")),
    )
    conn.execute(
        """
        INSERT INTO books (id, title, course_code, condition, price, seller_id, status)
        VALUES (20, 'Computer Networks', 'CS305', 'Like New', 280.0, 1, 'reserved')
        """
    )
    conn.execute(
        """
        INSERT INTO reservations (id, book_id, buyer_id, status)
        VALUES (200, 20, 2, 'active')
        """
    )
    conn.commit()
    conn.close()


@when("the buyer cancels that reservation")
def step_when_buyer_cancels(context):
    with context.client.session_transaction() as sess:
        sess["user_id"] = 2
    context.response = context.client.post("/reservations/200/cancel?format=json")


@then(
    'the reservation status becomes "{res_status}" '
    'and the book status becomes "{book_status}"'
)
def step_then_statuses_updated(context, res_status, book_status):
    assert context.response.status_code == 200
    conn = get_connection()
    res = conn.execute("SELECT status FROM reservations WHERE id = 200").fetchone()
    book = conn.execute("SELECT status FROM books WHERE id = 20").fetchone()
    conn.close()
    assert res["status"] == res_status
    assert book["status"] == book_status


@when("a different student tries to cancel that reservation")
def step_when_other_student_cancels(context):
    with context.client.session_transaction() as sess:
        sess["user_id"] = 3
    context.response = context.client.post("/reservations/200/cancel?format=json")


@then("the cancellation is forbidden with status 403")
def step_then_forbidden_403(context):
    assert context.response.status_code == 403
