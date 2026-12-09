import os
import tempfile
from behave import given, then, when

from src.db import filter_books_by_price, get_connection, init_db


@given("available books exist with prices {p1:f}, {p2:f}, and {p3:f}")
def step_given_books_with_prices(context, p1, p2, p3):
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(db_fd)
    os.environ["DATABASE_PATH"] = db_path
    context.price_db_path = db_path
    init_db()

    conn = get_connection()
    for idx, price in enumerate((p1, p2, p3), start=1):
        conn.execute(
            """
            INSERT INTO books (title, course_code, condition, price, status)
            VALUES (?, ?, 'Good', ?, 'available')
            """,
            (f"Book {idx}", f"CS10{idx}", price),
        )
    conn.commit()
    conn.close()


@when("I filter books by price range from {min_p:f} to {max_p:f}")
def step_when_filter_price_range(context, min_p, max_p):
    context.price_error = None
    context.price_results = []
    try:
        context.price_results = filter_books_by_price(min_price=min_p, max_price=max_p)
    except ValueError as exc:
        context.price_error = exc


@then("only books priced between {min_p:f} and {max_p:f} are returned")
def step_then_books_within_range(context, min_p, max_p):
    assert context.price_error is None
    assert len(context.price_results) == 2
    for book in context.price_results:
        assert min_p <= float(book["price"]) <= max_p


@then("an invalid price range error is raised")
def step_then_invalid_price_error(context):
    assert isinstance(context.price_error, ValueError)
