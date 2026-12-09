import os
import tempfile
from behave import given, when, then
from src.app import create_app
from src.db import get_connection


def _ensure_context(context):
    if not hasattr(context, "client"):
        db_fd, db_path = tempfile.mkstemp(suffix=".db")
        os.close(db_fd)
        os.environ["DATABASE_PATH"] = db_path
        context.db_path = db_path
        app = create_app()
        app.config["TESTING"] = True
        context.client = app.test_client()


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


def _create_book(client, title="OS", course_code="CS302", condition="New", price="200"):
    client.post(
        "/books/new",
        data={
            "title": title,
            "course_code": course_code,
            "condition": condition,
            "price": price,
            "image_url": "",
        },
        follow_redirects=False,
    )
    conn = get_connection()
    row = conn.execute("SELECT id FROM books ORDER BY id DESC LIMIT 1").fetchone()
    conn.close()
    return row["id"]


@given("a logged-in seller with a book listing")
def step_logged_in_seller_with_listing(context):
    _ensure_context(context)
    _register_and_login(context.client, "BDD Seller", "bdd_seller@ecu.edu.eg")
    context.book_id = _create_book(context.client)


@when("the seller deletes their own listing")
def step_seller_deletes_own_listing(context):
    context.response = context.client.post(
        f"/books/{context.book_id}/delete?format=json"
    )


@then("the listing is removed successfully")
def step_listing_removed_successfully(context):
    assert context.response.status_code == 200
    assert context.response.get_json().get("deleted") is True


@given("a book listing owned by another seller")
def step_listing_owned_by_other(context):
    _ensure_context(context)
    _register_and_login(context.client, "Original Owner", "orig_owner@ecu.edu.eg")
    context.book_id = _create_book(context.client)
    context.client.get("/logout", follow_redirects=True)


@when("another student attempts to delete that listing")
def step_other_student_attempts_delete(context):
    _register_and_login(context.client, "Second Student", "second_stu@ecu.edu.eg")
    context.response = context.client.post(
        f"/books/{context.book_id}/delete?format=json"
    )


@then("the delete request is forbidden with status 403")
def step_delete_forbidden_403(context):
    assert context.response.status_code == 403


@given("a logged-in student")
def step_logged_in_student(context):
    _ensure_context(context)
    _register_and_login(context.client, "BDD Student", "bdd_stu@ecu.edu.eg")


@when("the student attempts to delete a non-existent listing")
def step_delete_nonexistent(context):
    context.response = context.client.post("/books/99999/delete?format=json")


@then("the delete request returns status 404")
def step_delete_returns_404(context):
    assert context.response.status_code == 404
