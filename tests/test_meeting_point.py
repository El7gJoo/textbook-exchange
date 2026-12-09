from src.app import create_app
from src.db import (
    get_campus_meeting_points,
    get_connection,
    init_db,
    set_book_meeting_point,
)


def _create_sample_book(tmp_path, monkeypatch):
    db_file = tmp_path / "test_exchange.db"
    monkeypatch.setenv("DATABASE_PATH", str(db_file))
    init_db()

    conn = get_connection()
    cursor = conn.execute(
        """
        INSERT INTO books (title, course_code, condition, price, image_url, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("Discrete Math", "MATH201", "Good", 180.0, None, "available"),
    )
    book_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return book_id


def test_set_valid_meeting_point_in_db(tmp_path, monkeypatch):
    book_id = _create_sample_book(tmp_path, monkeypatch)
    valid_point = get_campus_meeting_points()[0]

    updated = set_book_meeting_point(book_id, valid_point)
    assert updated["id"] == book_id
    assert updated["meeting_point"] == valid_point


def test_set_invalid_meeting_point_raises_value_error(tmp_path, monkeypatch):
    book_id = _create_sample_book(tmp_path, monkeypatch)

    try:
        set_book_meeting_point(book_id, "Random Mall")
        assert False, "Expected ValueError for invalid meeting point"
    except ValueError:
        pass


def test_choose_meeting_point_via_post_route(tmp_path, monkeypatch):
    book_id = _create_sample_book(tmp_path, monkeypatch)
    app = create_app()
    client = app.test_client()

    response = client.post(
        f"/books/{book_id}/meeting-point",
        json={"meeting_point": "Main Library"},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["meeting_point"] == "Main Library"

    detail_resp = client.get(f"/books/{book_id}")
    assert detail_resp.status_code == 200
    assert b"Main Library" in detail_resp.data
