import os
import sqlite3
from flask import (
    Flask,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from src.db import (
    add_wishlist_item,
    cancel_reservation,
    delete_book_by_moderator,
    delete_book_by_seller,
    expire_stale_reservations,
    filter_books_by_condition,
    filter_books_by_price,
    get_campus_meeting_points,
    get_seller_rating_summary,
    get_connection,
    get_user_wishlist,
    init_db,
    is_user_moderator,
    rate_seller,
    remove_wishlist_item,
    search_books_by_course_code,
    search_books_by_title,
    set_book_meeting_point,
    update_book_listing,
)


def _fetch_book_with_seller(conn, book_id):
    return conn.execute(
        """
        SELECT b.id, b.title, b.course_code, b.condition, b.price,
               b.image_url, b.seller_id, b.status, b.meeting_point,
               u.name AS seller_name
        FROM books b
        LEFT JOIN users u ON b.seller_id = u.id
        WHERE b.id = ?
        """,
        (book_id,),
    ).fetchone()


def create_app():
    app = Flask(__name__, template_folder="templates")
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-set312")

    with app.app_context():
        init_db()

    @app.route("/")
    def index():
        expire_stale_reservations()
        q = request.args.get("q", "").strip()
        course_code = request.args.get("course_code", "").strip()
        condition = request.args.get("condition", "").strip()
        min_price = request.args.get("min_price", "").strip()
        max_price = request.args.get("max_price", "").strip()

        sql = """
            SELECT b.id, b.title, b.course_code, b.condition, b.price,
                   b.image_url, b.seller_id, b.status, u.name AS seller_name
            FROM books b
            LEFT JOIN users u ON b.seller_id = u.id
            WHERE 1=1
        """
        params = []

        if q:
            sql += " AND LOWER(b.title) LIKE ?"
            params.append(f"%{q.lower()}%")
        if course_code:
            sql += " AND UPPER(TRIM(b.course_code)) LIKE ?"
            params.append(f"%{course_code.upper()}%")
        if condition:
            sql += " AND LOWER(TRIM(b.condition)) = ?"
            params.append(condition.lower())
        if min_price:
            try:
                sql += " AND b.price >= ?"
                params.append(float(min_price))
            except ValueError:
                pass
        if max_price:
            try:
                sql += " AND b.price <= ?"
                params.append(float(max_price))
            except ValueError:
                pass

        sql += " ORDER BY b.id DESC"

        conn = get_connection()
        rows = conn.execute(sql, tuple(params)).fetchall()
        conn.close()
        books = [dict(row) for row in rows]

        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
            books=books,
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not name or not email or not password:
                err = "All fields are required."
                return render_template("register.html", error=err), 400

            if len(password) < 6:
                error_msg = "Password must be at least 6 characters."
                return render_template("register.html", error=error_msg), 400

            conn = get_connection()
            try:
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) "
                    "VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                err = "Email already registered."
                return render_template("register.html", error=err), 400

            user = conn.execute(
                "SELECT id, name, email, role FROM users WHERE email = ?", (email,)
            ).fetchone()
            conn.close()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["user_role"] = user["role"] or "student"
            return redirect(url_for("index"))

        return render_template("register.html", error=None)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            conn = get_connection()
            user = conn.execute(
                "SELECT id, name, email, password_hash, role FROM users "
                "WHERE email = ?",
                (email,),
            ).fetchone()
            conn.close()

            if not user or not check_password_hash(user["password_hash"], password):
                error_msg = "Invalid email or password."
                return render_template("login.html", error=error_msg), 401

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["user_role"] = user["role"] or "student"
            return redirect(url_for("index"))

        return render_template("login.html", error=None)

    @app.route("/books/new", methods=["GET", "POST"])
    def list_book():
        if not session.get("user_id"):
            err = "Please log in first."
            return render_template("login.html", error=err), 401

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            course_code = request.form.get("course_code", "").strip().upper()
            condition = request.form.get("condition", "").strip()
            price_raw = request.form.get("price", "").strip()
            image_url = request.form.get("image_url", "").strip()

            if not title or not course_code or not condition or not price_raw:
                error_msg = "All required fields must be filled."
                return render_template("list_book.html", error=error_msg), 400

            try:
                price = float(price_raw)
                if price <= 0:
                    raise ValueError
            except ValueError:
                error_msg = "Price must be greater than 0."
                return render_template("list_book.html", error=error_msg), 400

            conn = get_connection()
            conn.execute(
                "INSERT INTO books "
                "(title, course_code, condition, price, image_url, seller_id) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    title,
                    course_code,
                    condition,
                    price,
                    image_url,
                    session["user_id"],
                ),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("index"))

        return render_template("list_book.html", error=None)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/search")
    def search():
        expire_stale_reservations()
        course_code = request.args.get("course_code", "").strip()
        books = search_books_by_course_code(course_code) if course_code else []

        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        if wants_json:
            payload = {"course_code": course_code.upper(), "books": books}
            return jsonify(payload)

        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
            books=books,
            search_course_code=course_code.upper(),
        )

    @app.route("/books/<int:book_id>")
    def book_details(book_id):
        expire_stale_reservations()
        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)
        active_reservation = None
        if book is not None:
            active_reservation = conn.execute(
                "SELECT id, buyer_id, status FROM reservations "
                "WHERE book_id = ? AND status = 'active' "
                "ORDER BY id DESC LIMIT 1",
                (book_id,),
            ).fetchone()
        conn.close()

        if book is None:
            return render_template("book_detail.html", book=None), 404

        return render_template(
            "book_detail.html",
            book=book,
            active_reservation=active_reservation,
            meeting_points=get_campus_meeting_points(),
            is_moderator=is_user_moderator(session.get("user_id")),
            seller_rating=get_seller_rating_summary(book["seller_id"]),
        )

    @app.route("/books/<int:book_id>/meeting-point", methods=["POST"])
    def choose_meeting_point(book_id):
        payload = request.get_json(silent=True)
        if isinstance(payload, dict) and "meeting_point" in payload:
            meeting_point = payload.get("meeting_point")
            wants_json = True
        else:
            meeting_point = request.form.get("meeting_point", "")
            wants_json = (
                request.accept_mimetypes.best_match(["application/json", "text/html"])
                == "application/json"
            )

        try:
            updated_book = set_book_meeting_point(book_id, meeting_point)
        except LookupError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 404
            return render_template("book_detail.html", book=None), 404
        except ValueError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 400
            conn = get_connection()
            book = _fetch_book_with_seller(conn, book_id)
            conn.close()
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    meeting_point_error=str(exc),
                ),
                400,
            )

        if wants_json:
            return (
                jsonify(
                    {
                        "book": updated_book,
                        "meeting_point": updated_book["meeting_point"],
                    }
                ),
                200,
            )

    @app.route("/search/title")
    def search_by_title():
        title = request.args.get("title", "").strip()
        books = search_books_by_title(title) if title else []

        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        if wants_json:
            return jsonify({"title": title, "books": books})

        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
            books=books,
            search_title=title,
        )

    @app.route("/filter/condition")
    def filter_by_condition():
        condition = request.args.get("condition", "").strip()
        books = filter_books_by_condition(condition) if condition else []

        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        if wants_json:
            return jsonify({"condition": condition, "books": books})

        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
            books=books,
            filter_condition=condition,
        )

    @app.route("/books/<int:book_id>/reserve", methods=["POST"])
    def reserve_book(book_id):
        buyer_id = session.get("user_id")
        if not buyer_id:
            err = "Please log in to reserve a book."
            return render_template("login.html", error=err), 401

        expire_stale_reservations()
        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)

        if book is None:
            conn.close()
            return render_template("book_detail.html", book=None), 404

        if book["seller_id"] == buyer_id:
            conn.close()
            err = "You cannot reserve your own book."
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    error=err,
                ),
                400,
            )

        active_res = conn.execute(
            "SELECT id FROM reservations " "WHERE book_id = ? AND status = 'active'",
            (book_id,),
        ).fetchone()

        if book["status"] == "sold":
            conn.close()
            err = "This book has already been sold."
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    error=err,
                ),
                400,
            )

        if book["status"] == "reserved" or active_res is not None:
            conn.close()
            err = "This book is already reserved."
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    error=err,
                ),
                400,
            )

        conn.execute(
            "INSERT INTO reservations (book_id, buyer_id, status) "
            "VALUES (?, ?, 'active')",
            (book_id, buyer_id),
        )
        conn.execute(
            "UPDATE books SET status = 'reserved' WHERE id = ?",
            (book_id,),
        )
        conn.commit()
        updated_book = _fetch_book_with_seller(conn, book_id)
        conn.close()

        msg = "Book reserved successfully."
        return render_template(
            "book_detail.html",
            book=updated_book,
            meeting_points=get_campus_meeting_points(),
            message=msg,
        )

    @app.route("/my-reserved-books", methods=["GET"])
    def my_reserved_books():
        if not session.get("user_id"):
            return (
                render_template(
                    "my_reserved_books.html",
                    reservations=[],
                    error="Login required.",
                ),
                401,
            )

        expire_stale_reservations()
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT
                r.id AS reservation_id,
                r.book_id,
                r.meeting_point,
                r.status AS reservation_status,
                r.created_at,
                b.title AS book_title,
                b.course_code,
                b.price,
                u.id AS buyer_id,
                u.name AS buyer_name,
                u.email AS buyer_email
            FROM reservations r
            JOIN books b ON r.book_id = b.id
            JOIN users u ON r.buyer_id = u.id
            WHERE b.seller_id = ?
            ORDER BY r.id DESC
            """,
            (session["user_id"],),
        ).fetchall()
        conn.close()

        reservations_list = [dict(row) for row in rows]
        return render_template(
            "my_reserved_books.html",
            reservations=reservations_list,
            error=None,
        )

    @app.route("/books/<int:book_id>/mark-sold", methods=["POST"])
    def mark_book_as_sold(book_id):
        user_id = session.get("user_id")
        if not user_id:
            return render_template("login.html", error="Please log in first."), 401

        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)

        if book is None:
            conn.close()
            return render_template("book_detail.html", book=None), 404

        if book["seller_id"] != user_id:
            conn.close()
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    error="Only the seller can mark this book as sold.",
                ),
                403,
            )

        conn.execute(
            "UPDATE books SET status = 'sold' WHERE id = ?",
            (book_id,),
        )
        conn.execute(
            "UPDATE reservations SET status = 'completed' "
            "WHERE book_id = ? AND status = 'active'",
            (book_id,),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("book_details", book_id=book_id))

    @app.route("/books/<int:book_id>/delete", methods=["POST"])
    def delete_book_listing(book_id):
        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        user_id = session.get("user_id")
        if not user_id:
            if wants_json:
                return jsonify({"error": "Authentication required."}), 401
            return render_template("login.html", error="Please log in first."), 401

        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)
        conn.close()

        if book is None:
            if wants_json:
                return jsonify({"error": "Book not found."}), 404
            return render_template("book_detail.html", book=None), 404

        is_mod = is_user_moderator(user_id)
        if book["seller_id"] == user_id:
            result = delete_book_by_seller(book_id, user_id)
            if result == "deleted":
                if wants_json:
                    return jsonify({"deleted": True, "book_id": book_id}), 200
                return redirect(url_for("index"))

        if not is_mod:
            err = "Only the seller or a moderator can delete listings."
            if wants_json:
                return jsonify({"error": err}), 403
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    is_moderator=False,
                    error=err,
                ),
                403,
            )

        delete_book_by_moderator(book_id)
        if wants_json:
            return jsonify({"deleted": True, "book_id": book_id}), 200
        return redirect(url_for("index"))

    @app.route("/books/<int:book_id>/edit", methods=["POST"])
    def edit_book_listing(book_id):
        payload = request.get_json(silent=True)
        is_json_body = isinstance(payload, dict)
        wants_json = (
            is_json_body
            or request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )

        user_id = session.get("user_id")
        if not user_id:
            err = "Please log in first."
            if wants_json:
                return jsonify({"error": err}), 401
            return render_template("login.html", error=err), 401

        conn = get_connection()
        current_book = _fetch_book_with_seller(conn, book_id)
        conn.close()

        if current_book is None:
            if wants_json:
                return jsonify({"error": "Book not found."}), 404
            return render_template("book_detail.html", book=None), 404

        source = payload if is_json_body else request.form
        title = source.get("title", current_book["title"])
        course_code = source.get("course_code", current_book["course_code"])
        condition = source.get("condition", current_book["condition"])
        price = source.get("price", current_book["price"])
        image_url = source.get("image_url", current_book["image_url"])
        meeting_point = source.get("meeting_point", current_book["meeting_point"])

        try:
            updated_book = update_book_listing(
                book_id=book_id,
                seller_id=user_id,
                title=title,
                course_code=course_code,
                condition=condition,
                price=price,
                image_url=image_url,
                meeting_point=meeting_point,
            )
        except LookupError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 404
            return render_template("book_detail.html", book=None), 404
        except PermissionError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 403
            return (
                render_template(
                    "book_detail.html",
                    book=current_book,
                    meeting_points=get_campus_meeting_points(),
                    is_moderator=is_user_moderator(user_id),
                    error=str(exc),
                ),
                403,
            )
        except ValueError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 400
            return (
                render_template(
                    "book_detail.html",
                    book=current_book,
                    meeting_points=get_campus_meeting_points(),
                    is_moderator=is_user_moderator(user_id),
                    error=str(exc),
                ),
                400,
            )

        if wants_json:
            return jsonify({"book": updated_book}), 200
        return redirect(url_for("book_details", book_id=book_id))

    @app.route("/filter/price")
    def filter_by_price():
        min_price = request.args.get("min_price")
        max_price = request.args.get("max_price")
        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )

        try:
            books = filter_books_by_price(
                min_price=min_price,
                max_price=max_price,
            )
        except ValueError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 400
            return (
                render_template(
                    "index.html",
                    user_name=session.get("user_name"),
                    user_email=session.get("user_email"),
                    books=[],
                    min_price=min_price,
                    max_price=max_price,
                    price_filter_error=str(exc),
                ),
                400,
            )

        if wants_json:
            return jsonify(
                {
                    "min_price": min_price,
                    "max_price": max_price,
                    "books": books,
                }
            )

        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
            books=books,
            min_price=min_price,
            max_price=max_price,
        )

    @app.route("/reservations/<int:reservation_id>/cancel", methods=["POST"])
    def cancel_book_reservation(reservation_id):
        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        buyer_id = session.get("user_id")
        if not buyer_id:
            err = "Please log in to cancel a reservation."
            if wants_json:
                return jsonify({"error": err}), 401
            return render_template("login.html", error=err), 401

        try:
            updated = cancel_reservation(
                reservation_id=reservation_id,
                buyer_id=buyer_id,
            )
        except LookupError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 404
            return render_template("book_detail.html", book=None), 404
        except PermissionError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 403
            return (
                render_template(
                    "my_reserved_books.html",
                    reservations=[],
                    error=str(exc),
                ),
                403,
            )
        except ValueError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 400
            return (
                render_template(
                    "my_reserved_books.html",
                    reservations=[],
                    error=str(exc),
                ),
                400,
            )

        if wants_json:
            return jsonify({"cancelled": True, "reservation": updated}), 200
        return redirect(url_for("book_details", book_id=updated["book_id"]))

    @app.route("/books/<int:book_id>/admin-status", methods=["POST"])
    def admin_change_book_status(book_id):
        user_id = session.get("user_id")
        if not user_id or not is_user_moderator(user_id):
            return render_template("login.html", error="Admin access required."), 403

        new_status = (request.form.get("status") or "").strip().lower()
        if new_status not in ("available", "reserved", "sold"):
            return redirect(url_for("book_details", book_id=book_id))

        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)
        if book is None:
            conn.close()
            return render_template("book_detail.html", book=None), 404

        conn.execute("UPDATE books SET status = ? WHERE id = ?", (new_status, book_id))
        if new_status == "available":
            conn.execute(
                "UPDATE reservations SET status = 'cancelled' "
                "WHERE book_id = ? AND status = 'active'",
                (book_id,),
            )
        elif new_status == "sold":
            conn.execute(
                "UPDATE reservations SET status = 'completed' "
                "WHERE book_id = ? AND status = 'active'",
                (book_id,),
            )
        conn.commit()
        conn.close()
        return redirect(url_for("book_details", book_id=book_id))

    @app.route("/wishlist", methods=["GET", "POST"])
    def wishlist():
        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        user_id = session.get("user_id")
        if not user_id:
            err = "Please log in to manage your wish list."
            if wants_json:
                return jsonify({"error": err}), 401
            return render_template("login.html", error=err), 401

        error = None
        message = None
        if request.method == "POST":
            payload = request.get_json(silent=True)
            source = payload if isinstance(payload, dict) else request.form
            course_code = source.get("course_code", "")
            book_title = source.get("book_title", "")
            try:
                created = add_wishlist_item(
                    user_id=user_id,
                    course_code=course_code,
                    book_title=book_title,
                )
                if wants_json or isinstance(payload, dict):
                    return jsonify({"item": created}), 201
                message = f"Added {created['course_code']} to your wish list."
            except ValueError as exc:
                if wants_json or isinstance(payload, dict):
                    return jsonify({"error": str(exc)}), 400
                error = str(exc)

        items = get_user_wishlist(user_id)
        if wants_json:
            return jsonify({"items": items}), 200

        return render_template(
            "wishlist.html",
            items=items,
            error=error,
            message=message,
        )

    @app.route("/wishlist/<int:item_id>/delete", methods=["POST"])
    def delete_wishlist(item_id):
        wants_json = (
            request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        user_id = session.get("user_id")
        if not user_id:
            err = "Please log in first."
            if wants_json:
                return jsonify({"error": err}), 401
            return render_template("login.html", error=err), 401

        try:
            remove_wishlist_item(item_id=item_id, user_id=user_id)
        except LookupError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 404
            return redirect(url_for("wishlist"))
        except PermissionError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 403
            return redirect(url_for("wishlist"))

        if wants_json:
            return jsonify({"deleted": True, "item_id": item_id}), 200
        return redirect(url_for("wishlist"))

    @app.route("/books/<int:book_id>/rate", methods=["POST"])
    def rate_book_seller(book_id):
        payload = request.get_json(silent=True)
        is_json_body = isinstance(payload, dict)
        wants_json = (
            is_json_body
            or request.args.get("format") == "json"
            or request.accept_mimetypes.best == "application/json"
        )
        buyer_id = session.get("user_id")
        if not buyer_id:
            err = "Please log in to rate a seller."
            if wants_json:
                return jsonify({"error": err}), 401
            return render_template("login.html", error=err), 401

        conn = get_connection()
        book = _fetch_book_with_seller(conn, book_id)
        conn.close()
        if book is None:
            if wants_json:
                return jsonify({"error": "Book not found."}), 404
            return render_template("book_detail.html", book=None), 404

        source = payload if is_json_body else request.form
        rating = source.get("rating")
        comment = source.get("comment", "")

        try:
            created = rate_seller(
                book_id=book_id,
                buyer_id=buyer_id,
                rating=rating,
                comment=comment,
            )
        except LookupError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 404
            return render_template("book_detail.html", book=None), 404
        except PermissionError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 403
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    is_moderator=is_user_moderator(buyer_id),
                    seller_rating=get_seller_rating_summary(book["seller_id"]),
                    error=str(exc),
                ),
                403,
            )
        except ValueError as exc:
            if wants_json:
                return jsonify({"error": str(exc)}), 400
            return (
                render_template(
                    "book_detail.html",
                    book=book,
                    meeting_points=get_campus_meeting_points(),
                    is_moderator=is_user_moderator(buyer_id),
                    seller_rating=get_seller_rating_summary(book["seller_id"]),
                    error=str(exc),
                ),
                400,
            )

        if wants_json:
            return jsonify({"rating": created}), 201
        return render_template(
            "book_detail.html",
            book=book,
            meeting_points=get_campus_meeting_points(),
            is_moderator=is_user_moderator(buyer_id),
            seller_rating=get_seller_rating_summary(book["seller_id"]),
            message="Thank you! Your seller rating has been submitted.",
        )

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
