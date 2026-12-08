from src.app import create_app
from src.db import get_connection, search_books_by_course_code


def _configure_test_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_search.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_path))
    app = create_app()
    app.config["TESTING"] = True
    return app


def _seed_books():
    conn = get_connection()
    conn.executemany(
        """
        INSERT INTO books (
            title, course_code, condition, price,
            image_url, seller_id, status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                "Intro to Algorithms",
                "CS201",
                "Good",
                250.0,
                None,
                None,
                "available",
            ),
            (
                "Data Structures Notes",
                "cs201",
                "Fair",
                150.0,
                None,
                None,
                "available",
            ),
            (
                "Sold Algorithms Book",
                "CS201",
                "Good",
                200.0,
                None,
                None,
                "sold",
            ),
            ("Calculus I", "MATH101", "New", 300.0, None, None, "available"),
        ],
    )
    conn.commit()
    conn.close()


def test_search_case_insensitive_and_trimmed(tmp_path, monkeypatch):
    _configure_test_db(tmp_path, monkeypatch)
    _seed_books()

    results = search_books_by_course_code("  cs201  ")
    titles = [book["title"] for book in results]

    assert len(results) == 2
    assert "Intro to Algorithms" in titles
    assert "Data Structures Notes" in titles
    assert "Sold Algorithms Book" not in titles


def test_search_empty_or_missing(tmp_path, monkeypatch):
    _configure_test_db(tmp_path, monkeypatch)
    _seed_books()

    assert search_books_by_course_code("") == []
    assert search_books_by_course_code("   ") == []
    assert search_books_by_course_code("PHYS999") == []


def test_search_route_returns_matching_books_json(tmp_path, monkeypatch):
    app = _configure_test_db(tmp_path, monkeypatch)
    _seed_books()
    client = app.test_client()

    response = client.get("/search?course_code=math101&format=json")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["course_code"] == "MATH101"
    assert len(payload["books"]) == 1
    assert payload["books"][0]["title"] == "Calculus I"
