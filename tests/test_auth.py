import pytest
from src.app import create_app


@pytest.fixture
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "test_textbook.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_register_success(client):
    response = client.post(
        "/register",
        data={
            "name": "Youssef Ayman",
            "email": "youssef@ecu.edu.eg",
            "password": "secret123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Welcome, Youssef Ayman" in response.data


def test_register_duplicate_email(client):
    client.post(
        "/register",
        data={
            "name": "Youssef",
            "email": "youssef@ecu.edu.eg",
            "password": "secret123",
        },
    )
    response = client.post(
        "/register",
        data={
            "name": "Youssef 2",
            "email": "youssef@ecu.edu.eg",
            "password": "secret123",
        },
    )
    assert response.status_code == 400
    assert b"Email already registered." in response.data


def test_register_short_password(client):
    response = client.post(
        "/register",
        data={"name": "Youssef", "email": "youssef@ecu.edu.eg", "password": "123"},
    )
    assert response.status_code == 400
    assert b"Password must be at least 6 characters." in response.data


def test_login_and_logout_success(client):
    client.post(
        "/register",
        data={
            "name": "Youssef",
            "email": "youssef@ecu.edu.eg",
            "password": "secret123",
        },
    )
    client.get("/logout")

    response = client.post(
        "/login",
        data={"email": "youssef@ecu.edu.eg", "password": "secret123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Welcome, Youssef" in response.data

    logout_response = client.get("/logout", follow_redirects=True)
    assert b"Login" in logout_response.data


def test_login_invalid_credentials(client):
    response = client.post(
        "/login",
        data={"email": "nobody@ecu.edu.eg", "password": "wrongpassword"},
    )
    assert response.status_code == 401
    assert b"Invalid email or password." in response.data
