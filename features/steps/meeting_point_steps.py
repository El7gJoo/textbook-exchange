from behave import given, then, when

from src.app import create_app
from src.db import get_connection, init_db


@given('an available book titled "{title}" with course code "{course_code}" exists')
def step_create_available_book(context, title, course_code):
    init_db()
    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (title, course_code, "Like New", 220.0, None, "available"),
    )
    context.book_id = cursor.lastrowid
    conn.commit()
    conn.close()
    context.client = create_app().test_client()


@when('the buyer selects campus meeting point "{meeting_point}" for the book')
def step_select_meeting_point(context, meeting_point):
    context.response = context.client.post(
        f"/books/{context.book_id}/meeting-point",
        json={"meeting_point": meeting_point},
    )


@then('the book meeting point should be "{expected_point}"')
def step_verify_meeting_point(context, expected_point):
    assert context.response.status_code == 200
    payload = context.response.get_json()
    assert payload["meeting_point"] == expected_point
