from behave import given, then, when
from src.db import get_connection


@given(
    'an available book exists with title "{title}", '
    'course code "{course_code}", condition "{condition}", and price "{price}"'
)
def step_given_available_book_for_title_search(
    context, title, course_code, condition, price
):
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO books (
            title, course_code, condition, price,
            image_url, seller_id, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            course_code.upper(),
            condition,
            float(price),
            None,
            None,
            "available",
        ),
    )
    conn.commit()
    conn.close()


@when('the student searches by title "{query}"')
def step_when_student_searches_by_title(context, query):
    context.response = context.client.get(f"/search/title?title={query}&format=json")


@then('the search results should include book title "{expected_title}"')
def step_then_search_results_include_title(context, expected_title):
    assert context.response.status_code == 200
    data = context.response.get_json()
    titles = [b["title"] for b in data["books"]]
    assert expected_title in titles
