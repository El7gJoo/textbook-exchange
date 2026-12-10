from behave import given, when, then

from src.app import create_app
from src.db import get_connection


def _ensure_client(context):
    if not hasattr(context, "client") or context.client is None:
        app = create_app()
        app.config["TESTING"] = True
        context.client = app.test_client()
    return context.client


def _register_and_login(client, name, email, password="password123"):
    client.post(
        "/register",
        data={"name": name, "email": email, "password": password},
        follow_redirects=True,
    )
    client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


def _create_book(client, title="Data Structures",
                               course_code="CS204", condition="Good", price="180"):
    res = client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": condition,
            "price": price,
            "image_url": "https://example.com/ds.jpg",
        },
        follow_redirects=False,
    )
    if res.is_json and res.get_json() and "id" in res.get_json():
        return res.get_json()["id"]
    conn = get_connection()
    row = conn.execute("SELECT id FROM books ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return row["id"] if row else 1


@given("I am logged in as a seller with an existing book listing")
def step_logged_in_seller_with_book(context):
    client = _ensure_client(context)
    _register_and_login(client, "Seller One", "bdd_seller1@ecu.edu.eg")
    context.book_id = _create_book(client)


@when("I submit updated details for my book listing")
def step_submit_updated_details(context):
    client = _ensure_client(context)
    context.response = client.post(
        f"/books/{context.book_id}/edit",
        json={
            "title": "Data Structures Updated",
            "course_code": "CS205",
            "condition": "Like New",
            "price": "220",
        },
    )


@then("the book listing should reflect the updated information")
def step_verify_updated_listing(context):
    assert context.response.status_code in (200, 302)
    conn = get_connection()
    row = conn.execute(
        "SELECT title, price FROM books WHERE id = ?", (context.book_id,)
    ).fetchone()
    conn.close()
    assert row is not None
    assert row["title"] == "Data Structures Updated"
    assert float(row["price"]) == 220.0


@given("a book listing owned by another seller exists")
def step_another_seller_book_exists(context):
    client = _ensure_client(context)
    _register_and_login(client, "Original Owner", "bdd_owner@ecu.edu.eg")
    context.other_book_id = _create_book(client, title="Operating Systems", price="250")
    client.get("/logout", follow_redirects=True)


@given("I am logged in as a different user")
def step_logged_in_different_user(context):
    client = _ensure_client(context)
    _register_and_login(client, "Other Buyer", "bdd_other@ecu.edu.eg")


@when("I attempt to edit that book listing")
def step_attempt_edit_other_book(context):
    client = _ensure_client(context)
    context.response = client.post(
        f"/books/{context.other_book_id}/edit",
        json={"title": "Unauthorized Edit", "price": "50"},
    )


@then("the edit request should be rejected with a forbidden error")
def step_verify_forbidden(context):
    assert context.response.status_code == 403


@when("I submit a negative price for my book listing")
def step_submit_negative_price(context):
    client = _ensure_client(context)
    context.response = client.post(
        f"/books/{context.book_id}/edit",
        json={"price": "-25"},
    )


@then("the edit request should fail with a validation error")
def step_verify_validation_error(context):
    assert context.response.status_code == 400
