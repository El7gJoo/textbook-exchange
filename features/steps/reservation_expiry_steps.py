from datetime import datetime, timedelta, timezone

from behave import given, then, when

from src.db import expire_stale_reservations, get_connection


@given("a seller has a reserved book with an active reservation created 49 hours ago")
def step_given_old_reservation(context):
    conn = get_connection()
    conn.execute(
        "INSERT OR IGNORE INTO users (id, name, email, password_hash) "
        "VALUES (901, 'BDD Seller', 'bdd_seller@ecu.edu.eg', 'hash')"
    )
    conn.execute(
        "INSERT OR IGNORE INTO users (id, name, email, password_hash) "
        "VALUES (902, 'BDD Buyer', 'bdd_buyer@ecu.edu.eg', 'hash')"
    )
    conn.execute(
        "INSERT INTO books "
        "(title, course_code, condition, price, seller_id, status) "
        "VALUES ('Algorithms', 'CS302', 'Like New', 300.0, 901, 'reserved')"
    )
    book_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    context.bdd_book_id = book_id
    context.bdd_base_time = datetime(2026, 12, 1, 8, 0, 0, tzinfo=timezone.utc)

    conn.execute(
        "INSERT INTO reservations (book_id, buyer_id, status, created_at) "
        "VALUES (?, 902, 'active', ?)",
        (book_id, context.bdd_base_time.strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


@when("the 48-hour reservation expiry check runs")
def step_when_expiry_runs(context):
    check_time = context.bdd_base_time + timedelta(hours=49)
    expire_stale_reservations(now=check_time)


@then('the reservation status should be "{expected_status}"')
def step_then_reservation_status(context, expected_status):
    conn = get_connection()
    row = conn.execute(
        "SELECT status FROM reservations WHERE book_id = ? ORDER BY id DESC LIMIT 1",
        (context.bdd_book_id,),
    ).fetchone()
    conn.close()
    assert row["status"] == expected_status


@then('the book status should be "{expected_status}"')
def step_then_book_status(context, expected_status):
    conn = get_connection()
    row = conn.execute(
        "SELECT status FROM books WHERE id = ?",
        (context.bdd_book_id,),
    ).fetchone()
    conn.close()
    assert row["status"] == expected_status
