from werkzeug.security import generate_password_hash
from src.db import get_connection, init_db

CATALOG = [
    ("Python Crash Course (3rd Edition)", "CS101", "Like New", 320.0, "https://covers.openlibrary.org/b/isbn/9781718502703-L.jpg", "available", "Main Library"),
    ("Clean Code: Agile Software Craftsmanship", "SET312", "Good", 290.0, "https://covers.openlibrary.org/b/isbn/9780132350884-L.jpg", "available", "Engineering Building Gate"),
    ("Artificial Intelligence: A Modern Approach", "AI304", "Like New", 450.0, "https://covers.openlibrary.org/b/isbn/9780134610993-L.jpg", "available", "Main Library"),
    ("Computer Networking: A Top-Down Approach", "NET202", "Fair", 240.0, "https://covers.openlibrary.org/b/isbn/9780133594140-L.jpg", "sold", "Main Gate"),
    ("Introduction to Algorithms (CLRS)", "ALG201", "Good", 480.0, "https://covers.openlibrary.org/b/isbn/9780262046305-L.jpg", "available", "Main Library"),
    ("Design Patterns: Elements of Reusable OO Software", "SET312", "Like New", 340.0, "https://covers.openlibrary.org/b/isbn/9780201633610-L.jpg", "available", "Engineering Building Gate"),
    ("Deep Learning (Adaptive Computation & ML)", "ML350", "New", 520.0, "https://covers.openlibrary.org/b/isbn/9780262035613-L.jpg", "available", "Main Library"),
    ("Hands-On Machine Learning with Scikit-Learn & TensorFlow", "ML350", "Like New", 410.0, "https://covers.openlibrary.org/b/isbn/9781098125974-L.jpg", "reserved", "Student Cafeteria"),
    ("Database System Concepts (7th Edition)", "DB210", "Good", 310.0, "https://covers.openlibrary.org/b/isbn/9780078022159-L.jpg", "available", "Main Library"),
    ("Operating System Concepts (Silberschatz)", "OS205", "Good", 330.0, "https://covers.openlibrary.org/b/isbn/9781119800361-L.jpg", "available", "Engineering Building Gate"),
    ("Computer Organization and Design (RISC-V)", "ARC204", "Like New", 360.0, "https://covers.openlibrary.org/b/isbn/9780128203316-L.jpg", "available", "Engineering Building Gate"),
    ("Digital Image Processing (Gonzalez & Woods)", "CV410", "Like New", 430.0, "https://covers.openlibrary.org/b/isbn/9780133356724-L.jpg", "available", "Main Library"),
    ("Computer Vision: Algorithms and Applications", "CV410", "New", 460.0, "https://covers.openlibrary.org/b/isbn/9783030343712-L.jpg", "available", "Main Library"),
    ("The Pragmatic Programmer (20th Anniversary)", "SET312", "Like New", 310.0, "https://covers.openlibrary.org/b/isbn/9780135957059-L.jpg", "available", "Student Cafeteria"),
    ("Designing Data-Intensive Applications", "DB210", "New", 490.0, "https://covers.openlibrary.org/b/isbn/9781449373320-L.jpg", "available", "Main Library"),
    ("Structure and Interpretation of Computer Programs", "CS102", "Good", 270.0, "https://covers.openlibrary.org/b/isbn/9780262510875-L.jpg", "available", "Main Gate"),
    ("Fluent Python: Clear, Concise, and Effective Programming", "CS101", "Like New", 380.0, "https://covers.openlibrary.org/b/isbn/9781492056355-L.jpg", "available", "Main Library"),
    ("Automate the Boring Stuff with Python", "CS101", "Good", 210.0, "https://covers.openlibrary.org/b/isbn/9781593279929-L.jpg", "available", "Student Cafeteria"),
    ("Eloquent JavaScript (3rd Edition)", "WEB220", "Like New", 230.0, "https://covers.openlibrary.org/b/isbn/9781593279509-L.jpg", "available", "Student Cafeteria"),
    ("HTML and CSS: Design and Build Websites", "WEB220", "Good", 200.0, "https://covers.openlibrary.org/b/isbn/9781118008188-L.jpg", "available", "Main Gate"),
    ("You Don't Know JS Yet: Get Started", "WEB220", "New", 190.0, "https://covers.openlibrary.org/b/isbn/9781091210099-L.jpg", "available", "Student Cafeteria"),
    ("Refactoring: Improving the Design of Existing Code", "SET312", "Like New", 370.0, "https://covers.openlibrary.org/b/isbn/9780134757599-L.jpg", "available", "Engineering Building Gate"),
    ("Head First Design Patterns (2nd Edition)", "SET312", "Good", 320.0, "https://covers.openlibrary.org/b/isbn/9781492078005-L.jpg", "available", "Main Library"),
    ("Grokking Algorithms (2nd Edition)", "ALG201", "New", 280.0, "https://covers.openlibrary.org/b/isbn/9781633438538-L.jpg", "available", "Main Library"),
    ("Algorithms (Robert Sedgewick)", "ALG201", "Good", 350.0, "https://covers.openlibrary.org/b/isbn/9780321573513-L.jpg", "available", "Main Gate"),
    ("Discrete Mathematics and Its Applications", "MTH104", "Fair", 260.0, "https://covers.openlibrary.org/b/isbn/9781259676512-L.jpg", "available", "Main Gate"),
    ("Linear Algebra and Its Applications (Gilbert Strang)", "MTH202", "Good", 295.0, "https://covers.openlibrary.org/b/isbn/9780030105678-L.jpg", "available", "Main Library"),
    ("Probability and Statistics for Engineering", "STA201", "Good", 275.0, "https://covers.openlibrary.org/b/isbn/9781305251809-L.jpg", "available", "Student Cafeteria"),
    ("Computer Security: Principles and Practice", "SEC401", "Like New", 390.0, "https://covers.openlibrary.org/b/isbn/9780134794105-L.jpg", "available", "Engineering Building Gate"),
    ("Cryptography and Network Security (Stallings)", "SEC401", "Good", 340.0, "https://covers.openlibrary.org/b/isbn/9780134444284-L.jpg", "available", "Main Library"),
    ("TCP/IP Illustrated, Volume 1: The Protocols", "NET202", "Good", 365.0, "https://covers.openlibrary.org/b/isbn/9780321336316-L.jpg", "available", "Engineering Building Gate"),
    ("Modern Operating Systems (Andrew Tanenbaum)", "OS205", "Like New", 375.0, "https://covers.openlibrary.org/b/isbn/9780133591620-L.jpg", "available", "Main Library"),
    ("Linux Kernel Development (Robert Love)", "OS205", "Fair", 245.0, "https://covers.openlibrary.org/b/isbn/9780672329463-L.jpg", "available", "Engineering Building Gate"),
    ("The C Programming Language (K&R)", "CS102", "Good", 185.0, "https://covers.openlibrary.org/b/isbn/9780131103627-L.jpg", "available", "Main Library"),
    ("Effective Modern C++ (Scott Meyers)", "CS204", "Like New", 315.0, "https://covers.openlibrary.org/b/isbn/9781491903995-L.jpg", "available", "Engineering Building Gate"),
    ("C++ Primer (5th Edition)", "CS204", "Good", 345.0, "https://covers.openlibrary.org/b/isbn/9780321714114-L.jpg", "available", "Main Gate"),
    ("Effective Java (3rd Edition)", "CS206", "Like New", 335.0, "https://covers.openlibrary.org/b/isbn/9780134685991-L.jpg", "available", "Main Library"),
    ("Head First Java (3rd Edition)", "CS206", "New", 310.0, "https://covers.openlibrary.org/b/isbn/9781491910771-L.jpg", "available", "Student Cafeteria"),
    ("Compilers: Principles, Techniques, and Tools (Dragon Book)", "CMP402", "Good", 420.0, "https://covers.openlibrary.org/b/isbn/9780321486813-L.jpg", "available", "Main Library"),
    ("Introduction to the Theory of Computation (Sipser)", "TOC301", "Like New", 355.0, "https://covers.openlibrary.org/b/isbn/9781133187790-L.jpg", "available", "Main Library"),
    ("Pattern Recognition and Machine Learning (Bishop)", "ML350", "Like New", 470.0, "https://covers.openlibrary.org/b/isbn/9780387310732-L.jpg", "available", "Main Library"),
    ("Reinforcement Learning: An Introduction (Sutton & Barto)", "AI304", "New", 440.0, "https://covers.openlibrary.org/b/isbn/9780262039246-L.jpg", "available", "Main Library"),
    ("Natural Language Processing with Python", "NLP405", "Good", 265.0, "https://covers.openlibrary.org/b/isbn/9780596516499-L.jpg", "available", "Student Cafeteria"),
    ("Speech and Language Processing (Jurafsky)", "NLP405", "Like New", 415.0, "https://covers.openlibrary.org/b/isbn/9780131873216-L.jpg", "available", "Main Library"),
    ("Embedded Systems Architecture (ARM Cortex-M)", "EMB310", "Like New", 350.0, "https://covers.openlibrary.org/b/isbn/9781788832502-L.jpg", "available", "Engineering Building Gate"),
    ("Making Embedded Systems (Elecia White)", "EMB310", "Good", 290.0, "https://covers.openlibrary.org/b/isbn/9781449302146-L.jpg", "available", "Engineering Building Gate"),
    ("Digital Design and Computer Architecture", "ARC204", "Good", 330.0, "https://covers.openlibrary.org/b/isbn/9780123944245-L.jpg", "available", "Engineering Building Gate"),
    ("Software Engineering (Ian Sommerville)", "SET312", "Fair", 235.0, "https://covers.openlibrary.org/b/isbn/9780133943030-L.jpg", "available", "Main Gate"),
    ("Agile Estimating and Planning (Mike Cohn)", "MGT305", "Like New", 275.0, "https://covers.openlibrary.org/b/isbn/9780131479418-L.jpg", "available", "Student Cafeteria"),
    ("The Mythical Man-Month", "MGT305", "Good", 220.0, "https://covers.openlibrary.org/b/isbn/9780201835953-L.jpg", "available", "Main Gate"),
    ("SQL Performance Explained", "DB210", "Like New", 240.0, "https://covers.openlibrary.org/b/isbn/9783950307825-L.jpg", "available", "Main Library"),
    ("Learning SQL (Alan Beaulieu)", "DB210", "Good", 215.0, "https://covers.openlibrary.org/b/isbn/9781492057611-L.jpg", "available", "Student Cafeteria"),
    ("Flask Web Development (Miguel Grinberg)", "WEB220", "Like New", 285.0, "https://covers.openlibrary.org/b/isbn/9781491991732-L.jpg", "available", "Main Library"),
    ("Test-Driven Development with Python", "SET312", "New", 310.0, "https://covers.openlibrary.org/b/isbn/9781491958704-L.jpg", "available", "Engineering Building Gate"),
]

def seed():
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM reservations")
    conn.execute("DELETE FROM books")
    conn.execute("DELETE FROM users")

    import os
    admin_email = os.environ.get("ADMIN_EMAIL", "ya700594@gmail.com")
    admin_pass = os.environ.get("ADMIN_PASSWORD", "JOO!@#$.?1")
    users = [
        ("Youssef Admin", admin_email, generate_password_hash(admin_pass), "moderator"),
        ("Kerolls Essmat", "kerolls@university.edu", generate_password_hash("123456"), "student"),
        ("Mariam Khaled", "mariam@university.edu", generate_password_hash("123456"), "student"),
    ]
    conn.executemany(
        "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        users,
    )
    seller_rows = conn.execute("SELECT id FROM users ORDER BY id ASC").fetchall()
    seller_ids = [r["id"] for r in seller_rows]

    for idx, (title, code, cond, price, img, status, mp) in enumerate(CATALOG):
        sid = seller_ids[idx % len(seller_ids)]
        conn.execute(
            """INSERT INTO books (title, course_code, condition, price, image_url, seller_id, status, meeting_point)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (title, code, cond, price, img, sid, status, mp),
        )

    conn.commit()
    conn.close()
    print(f"Successfully seeded {len(users)} users (including Admin) and {len(CATALOG)} textbooks!")

if __name__ == "__main__":
    seed()
