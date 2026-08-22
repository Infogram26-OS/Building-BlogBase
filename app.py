"""
BlogBase - a small blog app used for Open Source Odyssey.

Run:
    python app.py

Open:
    http://127.0.0.1:5000
"""

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    abort
)

from werkzeug.security import check_password_hash

import sqlite3
import os
from datetime import datetime


app = Flask(__name__)

app.secret_key = "dev-secret-key"

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "blog.db"
)


# ==========================================
# DATABASE
# ==========================================

def get_db():
    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    # Enable foreign-key enforcement.
    # This also helps keep comments linked
    # to valid posts.
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def index():

    # FIX #5:
    # Pagination
    #
    # Example:
    # /?page=1
    # /?page=2
    #
    # 10 posts are displayed per page.

    page = request.args.get("page", 1, type=int)

    if page < 1:
        page = 1

    per_page = 10

    offset = (page - 1) * per_page

    conn = get_db()

    # FIX #5:
    # Get total number of posts.
    total_posts = conn.execute(
        "SELECT COUNT(*) AS total FROM posts"
    ).fetchone()["total"]

    # FIX #3:
    # One query gets posts AND comment counts.
    #
    # No N+1 query problem.
    posts = conn.execute(
        """
        SELECT
            posts.*,
            COUNT(comments.id) AS comment_count
        FROM posts
        LEFT JOIN comments
            ON comments.post_id = posts.id
        GROUP BY posts.id
        ORDER BY posts.id DESC
        LIMIT ? OFFSET ?
        """,
        (per_page, offset)
    ).fetchall()

    conn.close()

    total_pages = max(
        1,
        (total_posts + per_page - 1) // per_page
    )

    return render_template(
        "index.html",
        posts=posts,
        page=page,
        total_pages=total_pages
    )


# ==========================================
# POST DETAIL
# ==========================================

@app.route("/post/<int:post_id>")
def post_detail(post_id):

    conn = get_db()

    post = conn.execute(
        """
        SELECT *
        FROM posts
        WHERE id = ?
        """,
        (post_id,)
    ).fetchone()

    # FIX #6:
    # Missing post should return 404.
    if post is None:
        conn.close()
        abort(404)

    # Get comments belonging ONLY to this post.
    #
    # This prevents comments from another post
    # accidentally appearing here.
    comments = conn.execute(
        """
        SELECT *
        FROM comments
        WHERE post_id = ?
        ORDER BY id ASC
        """,
        (post_id,)
    ).fetchall()

    conn.close()

    return render_template(
        "post.html",
        post=post,
        comments=comments
    )


# ==========================================
# SEARCH
# ==========================================

@app.route("/search")
def search():

    query = request.args.get("q", "").strip()

    conn = get_db()

    # FIX #1:
    #
    # NEVER put user input directly into SQL.
    #
    # Bad:
    # f"SELECT ... '{query}'"
    #
    # Good:
    # use ? parameter.
    results = conn.execute(
        """
        SELECT *
        FROM posts
        WHERE title LIKE ?
        ORDER BY id DESC
        """,
        (f"%{query}%",)
    ).fetchall()

    conn.close()

    return render_template(
        "search.html",
        results=results,
        query=query
    )


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        conn = get_db()

        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        conn.close()

        # FIX #2:
        #
        # Verify password against the stored
        # Werkzeug password hash.
        if user and check_password_hash(
            user["password"],
            password
        ):

            session["user"] = username

            return redirect(
                url_for("index")
            )

        return render_template(
            "login.html",
            error="Invalid username or password"
        )

    return render_template(
        "login.html"
    )


# ==========================================
# LIKE
# ==========================================

@app.route(
    "/post/<int:post_id>/like",
    methods=["POST"]
)
def like_post(post_id):

    conn = get_db()

    post = conn.execute(
        """
        SELECT id
        FROM posts
        WHERE id = ?
        """,
        (post_id,)
    ).fetchone()

    if post is None:
        conn.close()
        abort(404)

    # FIX #7:
    #
    # Actually save the new like count
    # into SQLite.
    conn.execute(
        """
        UPDATE posts
        SET likes = likes + 1
        WHERE id = ?
        """,
        (post_id,)
    )

    conn.commit()

    conn.close()

    return redirect(
        url_for(
            "post_detail",
            post_id=post_id
        )
    )


# ==========================================
# 404 PAGE
# ==========================================

@app.errorhandler(404)
def page_not_found(error):

    return render_template(
        "404.html"
    ), 404


# ==========================================
# START APP
# ==========================================

if __name__ == "__main__":

    if not os.path.exists(DB_PATH):

        from seed import seed_database

        seed_database()

    app.run(
        debug=True,
        port=5000
    )