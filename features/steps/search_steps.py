import tempfile
from pathlib import Path
from behave import given, then, when

from src.app import create_app
from src.db import get_connection


@given('available books exist for course code "{course_code}"')
def step_given_books_exist(context, course_code):
    tmp_dir = tempfile.TemporaryDirectory()
    context._tmp_dir = tmp_dir
    db_path = Path(tmp_dir.name) / "behave_search.db"
    context._prev_db = None
    import os

    context._prev_db = os.environ.get("DATABASE_PATH")
    os.environ["DATABASE_PATH"] = str(db_path)

    app = create_app()
    app.config["TESTING"] = True
    context.client = app.test_client()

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
            "Intro to Algorithms",
            course_code.upper(),
            "Good",
            250.0,
            None,
            None,
            "available",
        ),
    )
    conn.commit()
    conn.close()


@when('I search for books with course code "{query}"')
def step_when_search_books(context, query):
    context.response = context.client.get(
        f"/search?course_code={query.strip()}&format=json"
    )


@then('the search results should contain "{title}"')
def step_then_results_contain(context, title):
    assert context.response.status_code == 200
    data = context.response.get_json()
    titles = [b["title"] for b in data["books"]]
    assert title in titles
    import os

    if context._prev_db is None:
        os.environ.pop("DATABASE_PATH", None)
    else:
        os.environ["DATABASE_PATH"] = context._prev_db
    context._tmp_dir.cleanup()
