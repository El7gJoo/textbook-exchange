import os
import sqlite3
from datetime import datetime, timedelta, timezone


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
        row["name"] for row in conn.execute("PRAGMA table_info(books)").fetchall()
    }
    if "meeting_point" not in columns:
        conn.execute("ALTER TABLE books ADD COLUMN meeting_point TEXT")


def _ensure_users_role_column(conn):
    columns = {
        row["name"] for row in conn.execute("PRAGMA table_info(users)").fetchall()
    }
    if "role" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'student'")


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'student'
        )
        """)
    _ensure_users_role_column(conn)
    conn.execute("""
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
        """)
    _ensure_books_meeting_point_column(conn)
    conn.execute("""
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
    conn.execute("""
        CREATE TABLE IF NOT EXISTS wishlists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            course_code TEXT NOT NULL,
            book_title TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS seller_ratings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            seller_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            rating INTEGER NOT NULL,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (book_id) REFERENCES books(id),
            FOREIGN KEY (seller_id) REFERENCES users(id),
            FOREIGN KEY (buyer_id) REFERENCES users(id)
        )
        """)
    conn.commit()
    conn.close()


def is_user_moderator(user_id):
    if not user_id:
        return False
    conn = get_connection()
    _ensure_users_role_column(conn)
    row = conn.execute(
        "SELECT role FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    conn.close()
    return bool(row and row["role"] == "moderator")


def delete_book_by_moderator(book_id):
    conn = get_connection()
    existing = conn.execute(
        "SELECT id FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()
    if existing is None:
        conn.close()
        return False

    conn.execute("DELETE FROM reservations WHERE book_id = ?", (book_id,))
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return True


def delete_book_by_seller(book_id, seller_id):
    if not seller_id:
        return "unauthorized"

    conn = get_connection()
    book = conn.execute(
        "SELECT id, seller_id FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()
    if book is None:
        conn.close()
        return "not_found"

    if book["seller_id"] != seller_id:
        conn.close()
        return "forbidden"

    conn.execute("DELETE FROM reservations WHERE book_id = ?", (book_id,))
    conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()
    return "deleted"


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
    active_rows = conn.execute("""
        SELECT r.id AS reservation_id, r.book_id, r.created_at, b.status
        FROM reservations r
        JOIN books b ON r.book_id = b.id
        WHERE r.status = 'active'
        """).fetchall()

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


def update_book_listing(
    book_id,
    seller_id,
    title,
    course_code,
    condition,
    price,
    image_url=None,
    meeting_point=None,
):
    cleaned_title = (title or "").strip()
    cleaned_course = (course_code or "").strip().upper()
    cleaned_condition = (condition or "").strip()

    if not cleaned_title or not cleaned_course or not cleaned_condition:
        raise ValueError("Title, course code, and condition are required.")

    try:
        numeric_price = float(price)
    except (TypeError, ValueError) as exc:
        raise ValueError("Price must be a valid number.") from exc

    if numeric_price <= 0:
        raise ValueError("Price must be greater than 0.")

    cleaned_meeting_point = None
    if meeting_point is not None and str(meeting_point).strip() != "":
        candidate_point = str(meeting_point).strip()
        if candidate_point not in CAMPUS_MEETING_POINTS:
            raise ValueError("Invalid campus meeting point.")
        cleaned_meeting_point = candidate_point

    conn = get_connection()
    _ensure_books_meeting_point_column(conn)
    existing = conn.execute(
        "SELECT id, seller_id, image_url, meeting_point "
        "FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()

    if existing is None:
        conn.close()
        raise LookupError("Book not found.")

    if existing["seller_id"] != seller_id:
        conn.close()
        raise PermissionError("Only the seller can edit this listing.")

    final_image_url = (
        image_url.strip()
        if isinstance(image_url, str)
        else (existing["image_url"] or "")
    )
    final_meeting_point = (
        cleaned_meeting_point
        if cleaned_meeting_point is not None
        else existing["meeting_point"]
    )

    conn.execute(
        """
        UPDATE books
        SET title = ?,
            course_code = ?,
            condition = ?,
            price = ?,
            image_url = ?,
            meeting_point = ?
        WHERE id = ?
        """,
        (
            cleaned_title,
            cleaned_course,
            cleaned_condition,
            numeric_price,
            final_image_url,
            final_meeting_point,
            book_id,
        ),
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


def cancel_reservation(reservation_id, buyer_id):
    conn = get_connection()
    reservation = conn.execute(
        """
        SELECT id, book_id, buyer_id, status
        FROM reservations
        WHERE id = ?
        """,
        (reservation_id,),
    ).fetchone()

    if reservation is None:
        conn.close()
        raise LookupError("Reservation not found.")

    if reservation["buyer_id"] != buyer_id:
        conn.close()
        raise PermissionError("You can only cancel your own reservation.")

    if reservation["status"] != "active":
        conn.close()
        raise ValueError("Only active reservations can be cancelled.")

    conn.execute(
        "UPDATE reservations SET status = 'cancelled' WHERE id = ?",
        (reservation_id,),
    )
    conn.execute(
        "UPDATE books SET status = 'available' WHERE id = ?",
        (reservation["book_id"],),
    )
    conn.commit()

    updated = conn.execute(
        """
        SELECT id, book_id, buyer_id, meeting_point, status, created_at
        FROM reservations
        WHERE id = ?
        """,
        (reservation_id,),
    ).fetchone()
    conn.close()
    return dict(updated)


def add_wishlist_item(user_id, course_code, book_title=""):
    if not user_id:
        raise PermissionError("Login required.")
    cleaned_code = (course_code or "").strip().upper()
    if not cleaned_code:
        raise ValueError("Course code is required.")
    cleaned_title = (book_title or "").strip()

    conn = get_connection()
    existing = conn.execute(
        """
        SELECT id FROM wishlists
        WHERE user_id = ? AND UPPER(TRIM(course_code)) = ?
          AND LOWER(TRIM(COALESCE(book_title, ''))) = ?
        """,
        (user_id, cleaned_code, cleaned_title.lower()),
    ).fetchone()
    if existing is not None:
        conn.close()
        raise ValueError("This item is already in your wish list.")

    cursor = conn.execute(
        """
        INSERT INTO wishlists (user_id, course_code, book_title)
        VALUES (?, ?, ?)
        """,
        (user_id, cleaned_code, cleaned_title),
    )
    item_id = cursor.lastrowid
    conn.commit()
    created = conn.execute(
        """
        SELECT id, user_id, course_code, book_title, created_at
        FROM wishlists WHERE id = ?
        """,
        (item_id,),
    ).fetchone()
    conn.close()
    return dict(created)


def get_user_wishlist(user_id):
    if not user_id:
        return []
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT w.id, w.user_id, w.course_code, w.book_title, w.created_at,
               (
                   SELECT COUNT(*) FROM books b
                   WHERE UPPER(TRIM(b.course_code)) = UPPER(TRIM(w.course_code))
                     AND (b.status = 'available' OR b.status IS NULL)
               ) AS available_matches
        FROM wishlists w
        WHERE w.user_id = ?
        ORDER BY w.id DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def remove_wishlist_item(item_id, user_id):
    if not user_id:
        raise PermissionError("Login required.")
    conn = get_connection()
    item = conn.execute(
        "SELECT id, user_id FROM wishlists WHERE id = ?",
        (item_id,),
    ).fetchone()
    if item is None:
        conn.close()
        raise LookupError("Wish list item not found.")
    if item["user_id"] != user_id:
        conn.close()
        raise PermissionError("You can only remove your own wish list items.")

    conn.execute("DELETE FROM wishlists WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return True


def rate_seller(book_id, buyer_id, rating, comment=""):
    if not buyer_id:
        raise PermissionError("Login required.")
    try:
        score = int(rating)
    except (TypeError, ValueError) as exc:
        raise ValueError("Rating must be an integer between 1 and 5.") from exc
    if score < 1 or score > 5:
        raise ValueError("Rating must be between 1 and 5.")

    conn = get_connection()
    book = conn.execute(
        "SELECT id, seller_id, status FROM books WHERE id = ?",
        (book_id,),
    ).fetchone()
    if book is None:
        conn.close()
        raise LookupError("Book not found.")
    if book["seller_id"] == buyer_id:
        conn.close()
        raise PermissionError("You cannot rate yourself.")
    if book["status"] != "sold":
        conn.close()
        raise ValueError("You can only rate a seller after the book is sold.")

    existing = conn.execute(
        "SELECT id FROM seller_ratings WHERE book_id = ? AND buyer_id = ?",
        (book_id, buyer_id),
    ).fetchone()
    if existing is not None:
        conn.close()
        raise ValueError("You have already rated this transaction.")

    cleaned_comment = (comment or "").strip()
    cursor = conn.execute(
        """
        INSERT INTO seller_ratings (book_id, seller_id, buyer_id, rating, comment)
        VALUES (?, ?, ?, ?, ?)
        """,
        (book_id, book["seller_id"], buyer_id, score, cleaned_comment),
    )
    rating_id = cursor.lastrowid
    conn.commit()
    created = conn.execute(
        """
        SELECT id, book_id, seller_id, buyer_id, rating, comment, created_at
        FROM seller_ratings WHERE id = ?
        """,
        (rating_id,),
    ).fetchone()
    conn.close()
    return dict(created)


def get_seller_rating_summary(seller_id):
    if not seller_id:
        return {"average": None, "count": 0, "reviews": []}
    conn = get_connection()
    stats = conn.execute(
        """
        SELECT AVG(rating) AS avg_rating, COUNT(*) AS total
        FROM seller_ratings
        WHERE seller_id = ?
        """,
        (seller_id,),
    ).fetchone()
    rows = conn.execute(
        """
        SELECT sr.id, sr.book_id, sr.rating, sr.comment, sr.created_at,
               u.name AS buyer_name
        FROM seller_ratings sr
        JOIN users u ON sr.buyer_id = u.id
        WHERE sr.seller_id = ?
        ORDER BY sr.id DESC
        """,
        (seller_id,),
    ).fetchall()
    conn.close()
    total = stats["total"] or 0
    avg = round(float(stats["avg_rating"]), 1) if total > 0 else None
    return {
        "average": avg,
        "count": total,
        "reviews": [dict(row) for row in rows],
    }
