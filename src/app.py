import os
import sqlite3
from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from src.db import get_connection, init_db


def create_app():
    app = Flask(__name__, template_folder="templates")
    app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-set312")

    with app.app_context():
        init_db()

    @app.route("/")
    def index():
        return render_template(
            "index.html",
            user_name=session.get("user_name"),
            user_email=session.get("user_email"),
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not name or not email or not password:
                return render_template("register.html", error="All fields are required."), 400

            if len(password) < 6:
                error_msg = "Password must be at least 6 characters."
                return render_template("register.html", error=error_msg), 400

            conn = get_connection()
            try:
                conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
                conn.commit()
            except sqlite3.IntegrityError:
                conn.close()
                return render_template("register.html", error="Email already registered."), 400

            user = conn.execute(
                "SELECT id, name, email FROM users WHERE email = ?", (email,)
            ).fetchone()
            conn.close()

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            return redirect(url_for("index"))

        return render_template("register.html", error=None)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            conn = get_connection()
            user = conn.execute(
                "SELECT id, name, email, password_hash FROM users WHERE email = ?",
                (email,),
            ).fetchone()
            conn.close()

            if not user or not check_password_hash(user["password_hash"], password):
                error_msg = "Invalid email or password."
                return render_template("login.html", error=error_msg), 401

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            return redirect(url_for("index"))

        return render_template("login.html", error=None)

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))
    @app.route("/books/new", methods=["GET", "POST"])
    def list_book():
        if not session.get("user_id"):
            return render_template("list_book.html", error="Login required."), 401

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            course_code = request.form.get("course_code", "").strip().upper()
            condition = request.form.get("condition", "").strip()
            price_raw = request.form.get("price", "").strip()
            image_url = request.form.get("image_url", "").strip()

            if not title or not course_code or not condition or not price_raw or not image_url:
                error_msg = "Title, course code, condition, price, and photo are required."
                return render_template("list_book.html", error=error_msg), 400

            try:
                price = float(price_raw)
            except ValueError:
                return render_template("list_book.html", error="Price must be a valid number."), 400

            if price <= 0:
                return render_template("list_book.html", error="Price must be greater than 0."), 400

            conn = get_connection()
            conn.execute(
                """
                INSERT INTO books (title, course_code, condition, price, image_url, seller_id)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title, course_code, condition, price, image_url, session["user_id"]),
            )
            conn.commit()
            conn.close()
            return redirect(url_for("index"))

        return render_template("list_book.html", error=None)
    
return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True)
