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
    conn = get_db()
    # BUG (performance / #5): loads every single post, no pagination,
    # no LIMIT — fine with 5 posts, terrible at scale.
    posts = conn.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()

    # BUG (performance / #3): N+1 query — fetches comment count
    # for each post individually inside a loop instead of one JOIN/GROUP BY.
    posts_with_counts = []
    for p in posts:
        count = conn.execute(
            "SELECT COUNT(*) as c FROM comments WHERE post_id = ?", (p["id"],)
        ).fetchone()["c"]
        posts_with_counts.append({**dict(p), "comment_count": count})

    conn.close()
    return render_template("index.html", posts=posts_with_counts)


@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    # BUG (#6): no check for post being None — visiting /post/9999
    # crashes with a 500 error instead of showing a friendly 404.
    comments = conn.execute(
        "SELECT * FROM comments WHERE post_id = ?", (post_id,)
    ).fetchall()
    conn.close()
    return render_template("post.html", post=post, comments=comments)


@app.route("/search")
def search():
    query = request.args.get("q", "")
    conn = get_db()
    # BUG (security / #1): SQL INJECTION.
    # User input is concatenated directly into the query string.
    # Try searching for:  ' OR '1'='1
    sql = f"SELECT * FROM posts WHERE title LIKE '%{query}%'"
    results = conn.execute(sql).fetchall()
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
        # BUG (security / #2): broken auth — password is never actually
        # checked against the stored password. Any password logs you in
        # as long as the username exists.
        if user:
            session["user"] = username
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")


@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    conn = get_db()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    # BUG (#7): likes counter doesn't persist to the database — it only
    # updates in memory for this request, so refreshing resets it.
    new_likes = post["likes"] + 1
    return redirect(url_for("post_detail", post_id=post_id))


if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from seed import seed_database
        seed_database()
    app.run(debug=True, port=5000)
