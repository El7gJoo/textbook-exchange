from behave import given, then, when
from werkzeug.security import generate_password_hash
from src.db import get_connection


@given(
    'a moderator account exists with name "{name}", '
    'email "{email}", and password "{password}"'
)
def step_given_moderator_exists(context, name, email, password):
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (name, email, password_hash, role) "
        "VALUES (?, ?, ?, 'moderator')",
        (name, email.lower(), generate_password_hash(password)),
    )
    conn.commit()
    conn.close()


@given(
    '"{seller_email}" has listed a book titled "{title}" ' 'for course "{course_code}"'
)
def step_given_seller_lists_book(context, seller_email, title, course_code):
    conn = get_connection()
    seller = conn.execute(
        "SELECT id FROM users WHERE email = ?",
        (seller_email.lower(),),
    ).fetchone()
    conn.execute(
        """
        INSERT INTO books (
            title, course_code, condition, price,
            image_url, seller_id, status
        )
        VALUES (?, ?, 'Good', 150.0, NULL, ?, 'available')
        """,
        (title, course_code.upper(), seller["id"]),
    )
    conn.commit()
    conn.close()


@when('moderator "{email}" deletes the listing titled "{title}"')
def step_when_moderator_deletes_listing(context, email, title):
    context.client.get("/logout")
    context.client.post(
        "/login",
        data={"email": email.lower(), "password": "password123"},
    )
    conn = get_connection()
    book = conn.execute(
        "SELECT id FROM books WHERE title = ?",
        (title,),
    ).fetchone()
    conn.close()
    context.response = context.client.post(
        f"/books/{book['id']}/delete",
        follow_redirects=False,
    )


@when('user "{email}" attempts to delete the listing titled "{title}"')
def step_when_user_attempts_delete(context, email, title):
    context.client.get("/logout")
    context.client.post(
        "/login",
        data={"email": email.lower(), "password": "password123"},
    )
    conn = get_connection()
    book = conn.execute(
        "SELECT id FROM books WHERE title = ?",
        (title,),
    ).fetchone()
    conn.close()
    context.response = context.client.post(
        f"/books/{book['id']}/delete",
        follow_redirects=False,
    )


@then('the listing "{title}" should no longer exist in the marketplace')
def step_then_listing_removed(context, title):
    assert context.response.status_code == 302
    conn = get_connection()
    book = conn.execute(
        "SELECT id FROM books WHERE title = ?",
        (title,),
    ).fetchone()
    conn.close()
    assert book is None


@then('the deletion should be forbidden and "{title}" remains listed')
def step_then_deletion_forbidden(context, title):
    assert context.response.status_code == 403
    conn = get_connection()
    book = conn.execute(
        "SELECT id FROM books WHERE title = ?",
        (title,),
    ).fetchone()
    conn.close()
    assert book is not None
