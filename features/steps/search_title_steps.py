from behave import given, then, when
from src.db import get_connection


@given(
    'an available book exists with title "{title}", course code "{course_code}", '
    'condition "{condition}", and price "{price}"'
)
def step_book_exists(context, title, course_code, condition, price):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, '', 'available')
        """,
        (title, course_code, condition, float(price)),
    )
    conn.commit()
    conn.close()


@when('the student searches by title "{title}"')
def step_search_title(context, title):
    context.response = context.client.get(f"/search/title?title={title}")


@then('the search results should include book title "{title}"')
def step_verify_title_in_results(context, title):
    assert context.response.status_code == 200
    assert title.encode("utf-8") in context.response.data
