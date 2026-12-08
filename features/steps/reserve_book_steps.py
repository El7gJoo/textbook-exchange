import sqlite3
from behave import given, then, when


def _get_book_id_by_title(db_path, title):
    conn = sqlite3.connect(db_path)
    row = conn.execute(
        "SELECT id FROM books WHERE title = ?", (title,)
    ).fetchone()
    conn.close()
    return row[0]


def _login_as(context, email, password="password123"):
    context.client.get("/logout")
    context.client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


@given('"{email}" has listed an available book titled "{title}" for course "{course_code}"')
def step_seller_lists_book(context, email, title, course_code):
    _login_as(context, email)
    context.client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": "Good",
            "price": "150",
        },
        follow_redirects=True,
    )
    context.client.get("/logout")


@given('"{email}" has already reserved the book titled "{title}"')
def step_buyer_already_reserved(context, email, title):
    book_id = _get_book_id_by_title(context.db_path, title)
    _login_as(context, email)
    context.client.post(f"/books/{book_id}/reserve")
    context.client.get("/logout")


@when('"{email}" reserves the book titled "{title}"')
def step_user_reserves_book(context, email, title):
    book_id = _get_book_id_by_title(context.db_path, title)
    _login_as(context, email)
    context.response = context.client.post(f"/books/{book_id}/reserve")


@then('the reservation succeeds and the book shows as "{expected_status}"')
def step_reservation_succeeds(context, expected_status):
    assert context.response.status_code == 200
    assert b"Book reserved successfully." in context.response.data
    assert expected_status.encode("utf-8") in context.response.data


@then('the reservation is rejected with message "{expected_message}"')
def step_reservation_rejected(context, expected_message):
    assert context.response.status_code == 400
    assert expected_message.encode("utf-8") in context.response.data
