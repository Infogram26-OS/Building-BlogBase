
"""
BlogBase - a small blog app used for Open Source Odyssey.
Run: python app.py
"""

from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "dev-secret-key"

DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")

@app.context_processor
def inject_current_year():
    return {"current_year": datetime.now().year}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    conn = get_db()

    # Pagination
    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        page = 1

    per_page = 10
    offset = (page - 1) * per_page

    # Single query for posts + comment counts.
    posts = conn.execute(
        """
        SELECT
            p.*,
            COUNT(c.id) AS comment_count
        FROM posts p
        LEFT JOIN comments c ON c.post_id = p.id
        GROUP BY p.id
        ORDER BY p.id DESC
        LIMIT ? OFFSET ?
        """,
        (per_page, offset),
    ).fetchall()

    # Total number of posts for pagination.
    total_posts = conn.execute(
        "SELECT COUNT(*) AS total FROM posts"
    ).fetchone()["total"]

    total_pages = (total_posts + per_page - 1) // per_page

    conn.close()

    return render_template(
        "index.html",
        posts=posts,
        page=page,
        total_pages=total_pages,
    )


@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db()

    post = conn.execute(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()

    # Proper 404 response for missing posts.
    if post is None:
        conn.close()
        return render_template("404.html"), 404

    comments = conn.execute(
        "SELECT * FROM comments WHERE post_id = ? ORDER BY id ASC",
        (post_id,),
    ).fetchall()

    conn.close()

    return render_template(
        "post.html",
        post=post,
        comments=comments,
        page_title=post["title"],
    )


@app.route("/search")
def search():
    query = request.args.get("q", "")

    conn = get_db()

    # Parameterized query prevents SQL injection.
    results = conn.execute(
        "SELECT * FROM posts WHERE title LIKE ?",
        (f"%{query}%",),
    ).fetchall()

    conn.close()

    return render_template(
        "search.html",
        results=results,
        query=query,
        page_title="Search",
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        conn.close()

        # Verify the password instead of only checking the username.
        if user and check_password_hash(user["password"], password):
            session["user"] = username
            return redirect(url_for("index"))

        return render_template(
            "login.html",
            error="Invalid credentials",
            page_title="Login",
        )

    return render_template(
        "login.html",
        page_title="Login",
    )


@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    conn = get_db()

    # Atomically increase the likes in the database.
    cursor = conn.execute(
        """
        UPDATE posts
        SET likes = likes + 1
        WHERE id = ?
        """,
        (post_id,),
    )

    conn.commit()

    # If no post was updated, show 404.
    if cursor.rowcount == 0:
        conn.close()
        return render_template("404.html"), 404

    conn.close()

    return redirect(url_for("post_detail", post_id=post_id))


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from seed import seed_database

        seed_database()

    app.run(debug=True, port=5000)