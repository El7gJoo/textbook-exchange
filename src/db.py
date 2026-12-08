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


def search_books_by_course_code(course_code):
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
def filter_books_by_price(min_price=None, max_price=None):
    if min_price is None and max_price is None:
        return []

    parsed_min = None
    parsed_max = None

    if min_price is not None and str(min_price).strip() != "":
        try:
            parsed_min = float(min_price)
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid minimum price.") from exc
        if parsed_min < 0:
            raise ValueError("Minimum price cannot be negative.")

    if max_price is not None and str(max_price).strip() != "":
        try:
            parsed_max = float(max_price)
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid maximum price.") from exc
        if parsed_max < 0:
            raise ValueError("Maximum price cannot be negative.")

    if parsed_min is None and parsed_max is None:
        return []

    if (
        parsed_min is not None
        and parsed_max is not None
        and parsed_min > parsed_max
    ):
        raise ValueError("Minimum price cannot exceed maximum price.")

    conn = get_connection()
    sql = """
        SELECT id, title, course_code, condition, price,
               image_url, seller_id, status
        FROM books
        WHERE (status = 'available' OR status IS NULL)
    """
    params = []

    if parsed_min is not None:
        sql += " AND price >= ?"
        params.append(parsed_min)

    if parsed_max is not None:
        sql += " AND price <= ?"
        params.append(parsed_max)

    sql += " ORDER BY id DESC"

    rows = conn.execute(sql, tuple(params)).fetchall()
    conn.close()
    return [dict(row) for row in rows]
    
