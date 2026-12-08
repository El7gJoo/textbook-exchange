import os
import sqlite3


def get_db_path():
    return os.environ.get("DATABASE_PATH", "textbook_exchange.db")


def get_connection():
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            course_code TEXT NOT NULL,
            condition TEXT NOT NULL,
            price REAL NOT NULL,
            image_url TEXT,
            seller_id INTEGER,
            status TEXT DEFAULT 'available',
            FOREIGN KEY (seller_id) REFERENCES users(id)
        )
    """)
    cursor.execute("""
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
    """)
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
