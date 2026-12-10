import os
import tempfile
import pytest

from src.app import create_app
from src.db import init_db


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()
    os.environ["DATABASE_PATH"] = db_path
    app = create_app()
    app.config["TESTING"] = True
    init_db()

    with app.test_client() as test_client:
        yield test_client

    os.close(db_fd)
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
        except PermissionError:
            pass


def test_stylesheet_defines_status_badges_and_alerts(client):
    res = client.get("/static/style.css")
    assert res.status_code == 200
    css = res.get_data(as_text=True)
    for cls in [
        ".status-badge",
        ".book-cover .status-badge",
        ".status-available",
        ".status-reserved",
        ".status-sold",
        ".alert-error",
        ".alert-success",
    ]:
        assert cls in css


def test_home_page_renders_status_badge_class_when_books_exist(client):
    client.post(
        "/register",
        data={
            "name": "UI Seller",
            "email": "ui_seller@example.com",
            "password": "password123",
        },
        follow_redirects=True,
    )
    client.post(
        "/books/new",
        data={
            "title": "Design Patterns",
            "course_code": "SE301",
            "condition": "New",
            "price": "200",
            "photo_url": "https://example.com/dp.jpg",
        },
        follow_redirects=True,
    )
    res = client.get("/")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "status-badge" in html
    assert "status-available" in html
