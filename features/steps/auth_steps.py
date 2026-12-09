import os
import tempfile
from behave import given, then, when
from src.app import create_app
from src.db import init_db


@given("the application database is clean")
def step_clean_db(context):
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    os.environ["DATABASE_PATH"] = db_path
    context.db_path = db_path
    init_db()
    app = create_app()
    app.config["TESTING"] = True
    context.client = app.test_client()


@given(
    (
        'a student account exists with name "{name}", '
        'email "{email}", and password "{password}"'
    )
)
def step_account_exists(context, name, email, password):
    context.client.post(
        "/register",
        data={"name": name, "email": email, "password": password},
    )
    context.client.get("/logout")


@when(
    (
        'the student registers with name "{name}", '
        'email "{email}", and password "{password}"'
    )
)
def step_register_student(context, name, email, password):
    context.response = context.client.post(
        "/register",
        data={"name": name, "email": email, "password": password},
        follow_redirects=True,
    )


@when('the student logs in with email "{email}" and password "{password}"')
def step_login_student(context, email, password):
    context.response = context.client.post(
        "/login",
        data={"email": email, "password": password},
        follow_redirects=True,
    )


@then('the student should see "{expected_text}" on the home page')
def step_verify_home_text(context, expected_text):
    assert context.response.status_code == 200
    assert expected_text.encode("utf-8") in context.response.data
