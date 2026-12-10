import os
import tempfile
from behave import given, then, when

from src.app import create_app


@given("a sold book listing exists from a seller")
def step_sold_book_exists(context):
    db_fd, db_path = tempfile.mkstemp()
    context._rating_db_fd = db_fd
    context._rating_db_path = db_path
    os.environ["DATABASE_PATH"] = db_path

    app = create_app()
    app.config["TESTING"] = True
    context.client = app.test_client()

    context.client.post(
        "/register",
        data={
            "name": "Trusted Seller",
            "email": "trusted_seller@example.com",
            "password": "password123",
        },
        follow_redirects=True,
    )
    context.client.post(
        "/books/new",
        data={
            "title": "Software Architecture",
            "course_code": "SET 312",
            "condition": "New",
            "price": "250",
        },
    )
    books = context.client.get(
        "/search?course_code=SET%20312&format=json"
    ).get_json()["books"]
    context.rated_book_id = books[0]["id"]
    context.client.post(f"/books/{context.rated_book_id}/mark-sold")
    context.client.get("/logout")


@when(
    'a logged-in buyer rates the seller {stars:d} stars with comment "{comment}"'
)
def step_buyer_rates_seller(context, stars, comment):
    context.client.post(
        "/register",
        data={
            "name": "Happy Buyer",
            "email": "happy_buyer@example.com",
            "password": "password123",
        },
        follow_redirects=True,
    )
    context.response = context.client.post(
        f"/books/{context.rated_book_id}/rate",
        data={"rating": str(stars), "comment": comment},
        follow_redirects=True,
    )


@then(
    'the seller\'s average rating "{expected_avg}" '
    'should be displayed on the book page'
)
def step_average_rating_displayed(context, expected_avg):
    assert context.response.status_code == 200
    assert expected_avg.encode("utf-8") in context.response.data

    if hasattr(context, "_rating_db_fd"):
        os.close(context._rating_db_fd)
    if hasattr(context, "_rating_db_path") and os.path.exists(
        context._rating_db_path
    ):
        os.remove(context._rating_db_path)
