from behave import then, when
from src.db import get_connection


@when(
    'the seller lists a book with title "{title}", course code "{course_code}", '
    'condition "{condition}", price "{price}", and photo "{image_url}"'
)
def step_list_book(context, title, course_code, condition, price, image_url):
    context.response = context.client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": condition,
            "price": price,
            "image_url": image_url,
        },
        follow_redirects=True,
    )


@then('the book "{title}" should be saved for course "{course_code}"')
def step_verify_book_saved(context, title, course_code):
    assert context.response.status_code == 200
    conn = get_connection()
    book = conn.execute(
        "SELECT title, course_code FROM books WHERE title = ? AND course_code = ?",
        (title, course_code),
    ).fetchone()
    conn.close()
    assert book is not None
