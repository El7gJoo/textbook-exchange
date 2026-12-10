import os
import tempfile
from behave import given, then, when

from src.app import create_app


@given("a logged-in student is on the wish list page")
def step_logged_in_student_on_wishlist(context):
    db_fd, db_path = tempfile.mkstemp()
    context._wishlist_db_fd = db_fd
    context._wishlist_db_path = db_path
    os.environ["DATABASE_PATH"] = db_path

    app = create_app()
    app.config["TESTING"] = True
    context.client = app.test_client()

    context.client.post(
        "/register",
        data={
            "name": "Wishlist Student",
            "email": "wishlist_bdd@example.com",
            "password": "password123",
        },
        follow_redirects=True,
    )
    res = context.client.get("/wishlist")
    assert res.status_code == 200


@when(
    'the student adds course code "{course_code}" '
    'with preferred title "{book_title}"'
)
def step_student_adds_wishlist_item(context, course_code, book_title):
    context.response = context.client.post(
        "/wishlist",
        data={"course_code": course_code, "book_title": book_title},
        follow_redirects=True,
    )


@then('"{course_code}" should appear in the student\'s wish list')
def step_course_code_appears_in_wishlist(context, course_code):
    assert context.response.status_code == 200
    assert course_code.encode("utf-8") in context.response.data

    if hasattr(context, "_wishlist_db_fd"):
        os.close(context._wishlist_db_fd)
    if hasattr(context, "_wishlist_db_path") and os.path.exists(
        context._wishlist_db_path
    ):
        os.remove(context._wishlist_db_path)
