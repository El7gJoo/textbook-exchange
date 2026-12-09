from datetime import datetime, timedelta, timezone
import os
import sqlite3


def get_db_path():
    return os.environ.get("DATABASE_PATH", "textbook_exchange.db")


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


CAMPUS_MEETING_POINTS = [
    "Main Library",
    "Student Cafeteria",
    "Engineering Building Gate",
    "Main Gate",
]


def get_campus_meeting_points():
    return list(CAMPUS_MEETING_POINTS)


def _ensure_books_meeting_point_column(conn):
    columns = {
        row["name"]
        for row in conn.execute("PRAGMA table_info(books)").fetchall()
    }
    if "meeting_point" not in columns:
        conn.execute("ALTER TABLE books ADD COLUMN meeting_point TEXT")


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            course_code TEXT NOT NULL,
            condition TEXT NOT NULL,
            price REAL NOT NULL,
            image_url TEXT,
            seller_id INTEGER,
            status TEXT DEFAULT 'available',
            meeting_point TEXT,
            FOREIGN KEY (seller_id) REFERENCES users(id)
        )
        """
    )
    _ensure_books_meeting_point_column(conn)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            meeting_point TEXT,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (buyer_id) REFERENCES users(id)
        )
        """
    )
    conn.commit()
    conn.close()


def _parse_timestamp(value):
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def expire_stale_reservations(now=None):
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)

    cutoff = current_time - timedelta(hours=48)
    conn = get_connection()
    active_rows = conn.execute(
        """
        SELECT r.id AS reservation_id, r.book_id, r.created_at, b.status
        FROM reservations r
        JOIN books b ON r.book_id = b.id
        WHERE r.status = 'active'
        """
    ).fetchall()

    expired_count = 0
    for row in active_rows:
        if row["status"] == "sold":
            continue
        created_at = _parse_timestamp(row["created_at"])
        if created_at <= cutoff:
            conn.execute(
                "UPDATE reservations SET status = 'expired' WHERE id = ?",
                (row["reservation_id"],),
            )
            conn.execute(
                "UPDATE books SET status = 'available' "
                "WHERE id = ? AND status = 'reserved'",
                (row["book_id"],),
            )
            expired_count += 1

    conn.commit()
    conn.close()
    return expired_count


def search_books_by_course_code(course_code):
    expire_stale_reservations()
    normalized_code = (course_code or "").strip().upper()
    if not normalized_code:
        return []

    conn = get_connection()
    sql = """
        SELECT id, title, course_code, condition, price,
               image_url, seller_id, status
        FROM books
        WHERE UPPER(TRIM(course_code)) = ?
          AND (status = 'available' OR status IS NULL)
        ORDER BY id DESC
    """
    rows = conn.execute(sql, (normalized_code,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]

def search_books_by_title(title):
    normalized_title = (title or "").strip()
    if not normalized_title:
        return []

    conn = get_connection()
    sql = """
        SELECT id, title, course_code, condition, price,
               image_url, seller_id, status
        FROM books
        WHERE LOWER(TRIM(title)) LIKE ?
          AND (status = 'available' OR status IS NULL)
        ORDER BY id DESC
    """
    rows = conn.execute(sql, (f"%{normalized_title.lower()}%",)).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def set_book_meeting_point(book_id, meeting_point):
    cleaned_point = (meeting_point or "").strip()
    if not cleaned_point:
        raise ValueError("Meeting point is required.")
    if cleaned_point not in CAMPUS_MEETING_POINTS:
        raise ValueError("Invalid campus meeting point.")

    conn = get_connection()
    _ensure_books_meeting_point_column(conn)
    existing = conn.execute(
        "SELECT id FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()
    if existing is None:
        conn.close()
        raise LookupError("Book not found.")

    conn.execute(
        "UPDATE books SET meeting_point = ? WHERE id = ?",
        (cleaned_point, book_id),
    )
    conn.commit()
    updated = conn.execute(
        """
        SELECT id, title, course_code, condition, price,
               image_url, seller_id, status, meeting_point
        FROM books
        WHERE id = ?
        """,
        (book_id,),
    ).fetchone()
    conn.close()
    return dict(updated)
    def filter_books_by_condition(condition):
    normalized_condition = (condition or "").strip().lower()
    if not normalized_condition:
        return []

    conn = get_connection()
    sql = """
        SELECT id, title, course_code, condition, price,
               image_url, seller_id, status
        FROM books
        WHERE LOWER(TRIM(condition)) = ?
          AND (status = 'available' OR status IS NULL)
        ORDER BY id DESC
    """
    rows = conn.execute(sql, (normalized_condition,)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
