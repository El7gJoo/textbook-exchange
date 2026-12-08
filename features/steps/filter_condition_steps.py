from behave import given, then, when
from src.db import get_connection


@given(
    'an available book exists with title "{title}", course code "{course_code}", '
    'condition "{condition}", and price "{price}"'
)
def step_available_book_with_condition(context, title, course_code, condition, price):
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


@when('the student filters books by condition "{condition}"')
def step_filter_by_condition(context, condition):
    context.response = context.client.get(
        f"/filter/condition?condition={condition}"
    )


@then('the filter results should include book title "{title}"')
def step_filter_includes_book(context, title):
    assert context.response.status_code == 200
    assert title.encode("utf-8") in context.response.data


@then('the filter results should not include book title "{title}"')
def step_filter_excludes_book(context, title):
    assert context.response.status_code == 200
    assert title.encode("utf-8") not in context.response.data
