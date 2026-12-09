from werkzeug.security import generate_password_hash
from src.db import init_db, get_connection


def seed_marketplace():
    init_db()
    conn = get_connection()

    conn.execute("DELETE FROM reservations")
    conn.execute("DELETE FROM books")
    conn.execute("DELETE FROM users")

    # معرفة أعمدة جدول users تلقائياً
    user_cols = [row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()]

    users_data = [
        (1, "Youssef Ayman", "youssef@ecu.edu.eg", generate_password_hash("123456"), False),
        (2, "Kerolls Essmat", "kerolls@ecu.edu.eg", generate_password_hash("123456"), False),
        (3, "Ziad Abdo", "ziad@ecu.edu.eg", generate_password_hash("123456"), False),
        (4, "Platform Admin", "admin@ecu.edu.eg", generate_password_hash("123456"), True),
    ]

    for uid, name, email, pw_hash, is_mod in users_data:
        if "role" in user_cols:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash, role) VALUES (?, ?, ?, ?, ?)",
                (uid, name, email, pw_hash, "moderator" if is_mod else "student"),
            )
        elif "is_moderator" in user_cols:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash, is_moderator) VALUES (?, ?, ?, ?, ?)",
                (uid, name, email, pw_hash, 1 if is_mod else 0),
            )
        elif "is_admin" in user_cols:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash, is_admin) VALUES (?, ?, ?, ?, ?)",
                (uid, name, email, pw_hash, 1 if is_mod else 0),
            )
        else:
            conn.execute(
                "INSERT INTO users (id, name, email, password_hash) VALUES (?, ?, ?, ?)",
                (uid, name, email, pw_hash),
            )

    books = [
        (
            "Python Crash Course (3rd Edition)",
            "CS101",
            "Like New",
            320.0,
            "https://covers.openlibrary.org/b/isbn/9781718502703-L.jpg",
            1,
            "available",
            "Main Library Entrance",
        ),
        (
            "Fluent Python: Clear, Concise, and Effective Programming",
            "CS205",
            "New",
            480.0,
            "https://covers.openlibrary.org/b/isbn/9781492056355-L.jpg",
            2,
            "available",
            "Engineering Building Lobby",
        ),
        (
            "Artificial Intelligence: A Modern Approach (4th Edition)",
            "AI301",
            "Like New",
            550.0,
            "https://covers.openlibrary.org/b/isbn/9780134610993-L.jpg",
            1,
            "available",
            "Student Cafeteria",
        ),
        (
            "Hands-On Machine Learning with Scikit-Learn, Keras & TensorFlow",
            "AI304",
            "New",
            600.0,
            "https://covers.openlibrary.org/b/isbn/9781098125974-L.jpg",
            3,
            "available",
            "Main Library Entrance",
        ),
        (
            "Deep Learning (Adaptive Computation and Machine Learning)",
            "AI402",
            "Good",
            450.0,
            "https://covers.openlibrary.org/b/isbn/9780262035613-L.jpg",
            2,
            "available",
            "Campus Main Gate",
        ),
        (
            "Operating System Concepts (10th Edition - Dinosaur Book)",
            "CS301",
            "Good",
            380.0,
            "https://covers.openlibrary.org/b/isbn/9781119800361-L.jpg",
            1,
            "reserved",
            "Engineering Building Lobby",
        ),
        (
            "Modern Operating Systems (Andrew S. Tanenbaum)",
            "CS301",
            "Fair",
            260.0,
            "https://covers.openlibrary.org/b/isbn/9780133591620-L.jpg",
            3,
            "available",
            "Student Cafeteria",
        ),
        (
            "CSS: The Definitive Guide (Visual Presentation for the Web)",
            "WEB102",
            "Like New",
            290.0,
            "https://covers.openlibrary.org/b/isbn/9781449393199-L.jpg",
            2,
            "available",
            "Student Cafeteria",
        ),
        (
            "HTML and CSS: Design and Build Websites (Jon Duckett)",
            "WEB101",
            "New",
            340.0,
            "https://covers.openlibrary.org/b/isbn/9781118008188-L.jpg",
            1,
            "available",
            "Main Library Entrance",
        ),
        (
            "Introduction to Algorithms (CLRS - 4th Edition)",
            "CS201",
            "Good",
            520.0,
            "https://covers.openlibrary.org/b/isbn/9780262046305-L.jpg",
            3,
            "available",
            "Main Library Entrance",
        ),
        (
            "Clean Code: A Handbook of Agile Software Craftsmanship",
            "SE312",
            "Like New",
            360.0,
            "https://covers.openlibrary.org/b/isbn/9780132350884-L.jpg",
            2,
            "available",
            "Engineering Building Lobby",
        ),
        (
            "Computer Networking: A Top-Down Approach",
            "NET202",
            "Fair",
            240.0,
            "https://covers.openlibrary.org/b/isbn/9780133594140-L.jpg",
            1,
            "sold",
            "Campus Main Gate",
        ),
    ]

    conn.executemany(
        """
        INSERT INTO books (
            title, course_code, condition, price, image_url, seller_id, status, meeting_point
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        books,
    )

    os_book = conn.execute(
        "SELECT id FROM books WHERE title LIKE 'Operating System Concepts%'"
    ).fetchone()
    if os_book:
        conn.execute(
            """
            INSERT INTO reservations (book_id, buyer_id, meeting_point, status)
            VALUES (?, ?, ?, 'active')
            """,
            (os_book["id"], 2, "Engineering Building Lobby"),
        )

    conn.commit()
    conn.close()
    print("Successfully seeded 4 users and 12 real programming textbooks!")


if __name__ == "__main__":
    seed_marketplace()
