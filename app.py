"""
BlogBase - a small Flask + SQLite blog app.

Run:
    pip install -r requirements.txt
    python app.py
"""

from datetime import datetime
import os
import sqlite3

from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key")
DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")

POSTS_PER_PAGE = 10
MAX_COMMENT_LENGTH = 500


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@app.context_processor
def inject_globals():
    return {"current_year": datetime.now().year}


@app.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    page = max(page, 1)
    offset = (page - 1) * POSTS_PER_PAGE

    conn = get_db()

    total = conn.execute(
        "SELECT COUNT(*) FROM posts"
    ).fetchone()[0]

    posts = conn.execute(
        """
        SELECT
            p.*,
            COUNT(c.id) AS comment_count
        FROM posts AS p
        LEFT JOIN comments AS c ON c.post_id = p.id
        GROUP BY p.id
        ORDER BY p.id DESC
        LIMIT ? OFFSET ?
        """,
        (POSTS_PER_PAGE, offset),
    ).fetchall()

    conn.close()

    total_pages = max(
        1, (total + POSTS_PER_PAGE - 1) // POSTS_PER_PAGE
    )

    if page > total_pages:
        abort(404)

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

    if post is None:
        conn.close()
        abort(404)

    comments = conn.execute(
        """
        SELECT id, author, text
        FROM comments
        WHERE post_id = ?
        ORDER BY id ASC
        """,
        (post_id,),
    ).fetchall()

    conn.close()

    return render_template(
        "post.html",
        post=post,
        comments=comments,
    )


@app.route("/search")
def search():
    query = request.args.get("q", "").strip()

    if len(query) > 100:
        query = query[:100]

    conn = get_db()

    results = conn.execute(
        """
        SELECT *
        FROM posts
        WHERE title LIKE ? COLLATE NOCASE
        ORDER BY id DESC
        """,
        (f"%{query}%",),
    ).fetchall()

    conn.close()

    return render_template(
        "search.html",
        results=results,
        query=query,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template(
                "login.html",
                error="Username and password are required.",
            )

        conn = get_db()

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,),
        ).fetchone()

        if user is None:
            conn.close()
            return render_template(
                "login.html",
                error="Invalid credentials",
            )

        stored_password = user["password"]

        # Normal secure path.
        valid = False
        if stored_password.startswith(("pbkdf2:", "scrypt:")):
            valid = check_password_hash(stored_password, password)

        # Compatibility path for an old database seeded with plaintext.
        # Successful legacy login is immediately upgraded to a hash.
        if not valid and stored_password == password:
            valid = True
            conn.execute(
                "UPDATE users SET password = ? WHERE id = ?",
                (generate_password_hash(password), user["id"]),
            )
            conn.commit()

        conn.close()

        if not valid:
            return render_template(
                "login.html",
                error="Invalid credentials",
            )

        session.clear()
        session["user"] = username

        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    conn = get_db()

    cursor = conn.execute(
        """
        UPDATE posts
        SET likes = likes + 1
        WHERE id = ?
        """,
        (post_id,),
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        abort(404)

    return redirect(url_for("post_detail", post_id=post_id))


@app.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    if "user" not in session:
        return redirect(url_for("login"))

    text = request.form.get("text", "").strip()

    if not text:
        return redirect(url_for("post_detail", post_id=post_id))

    if len(text) > MAX_COMMENT_LENGTH:
        return redirect(url_for("post_detail", post_id=post_id))

    conn = get_db()

    post_exists = conn.execute(
        "SELECT 1 FROM posts WHERE id = ?",
        (post_id,),
    ).fetchone()

    if post_exists is None:
        conn.close()
        abort(404)

    conn.execute(
        """
        INSERT INTO comments (post_id, author, text)
        VALUES (?, ?, ?)
        """,
        (post_id, session["user"], text),
    )

    conn.commit()
    conn.close()

    return redirect(url_for("post_detail", post_id=post_id))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from seed import seed_database

        seed_database()

    app.run(debug=True, port=5000)
