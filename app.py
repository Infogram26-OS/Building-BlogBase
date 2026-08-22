"""
BlogBase - a small blog app used for Open Source Odyssey.
Run: python app.py  (visit http://localhost:5000)

NOTE FOR CONTRIBUTORS:
This app has several intentional issues. See the Issues tab (or ISSUES.md
if running locally without GitHub) for the full list. Good luck!
"""
from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "dev-secret-key"  # fine for the workshop, not for production

DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    conn = get_db()
    # FIX (#3 + #5): single JOIN query instead of N+1, plus LIMIT/OFFSET
    # for pagination instead of loading every post.
    posts = conn.execute("""
        SELECT p.*, COUNT(c.id) as comment_count
        FROM posts p
        LEFT JOIN comments c ON c.post_id = p.id
        GROUP BY p.id
        ORDER BY p.id DESC
        LIMIT ? OFFSET ?
    """, (per_page, offset)).fetchall()
    conn.close()

    posts = [dict(p) for p in posts]
    return render_template("index.html", posts=posts, page=page)


@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()

    # FIX (#6): handle missing post with a proper 404 instead of crashing.
    if post is None:
        conn.close()
        return render_template("404.html"), 404

    comments = conn.execute(
        "SELECT * FROM comments WHERE post_id = ?", (post_id,)
    ).fetchall()
    conn.close()
    return render_template("post.html", post=post, comments=comments)


@app.route("/search")
def search():
    query = request.args.get("q", "")
    conn = get_db()
    # FIX (#1): parameterized query instead of string formatting —
    # prevents SQL injection.
    sql = "SELECT * FROM posts WHERE title LIKE ?"
    results = conn.execute(sql, (f"%{query}%",)).fetchall()
    conn.close()
    return render_template("search.html", results=results, query=query)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        # FIX (#2): actually verify the password instead of trusting
        # username alone. Passwords are stored in plaintext (see seed.py),
        # so a direct comparison is correct here.
        if user and user["password"] == password:
            session["user"] = username
            return redirect(url_for("index"))

        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")


@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    conn = get_db()
    # FIX (#7): persist the like to the database with an UPDATE +
    # commit, instead of only updating an in-memory variable.
    conn.execute("UPDATE posts SET likes = likes + 1 WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("post_detail", post_id=post_id))


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from seed import seed_database
        seed_database()
    app.run(debug=True, port=5000)