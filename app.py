import os
import sqlite3

from flask import Flask, redirect, render_template, request, session, url_for

from seed import seed_database

app = Flask(__name__)
app.secret_key = "blogbase-dev-secret"
DB_PATH = "blog.db"


if not os.path.exists(DB_PATH):
    seed_database(DB_PATH)


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    conn = get_db_connection()
    # INTENTIONAL BUG 5: loads all posts with no pagination or LIMIT.
    posts = conn.execute("SELECT id, title, author, likes FROM posts ORDER BY id DESC").fetchall()

    posts_with_counts = []
    for post in posts:
        # INTENTIONAL BUG 3: N+1 query pattern for counting comments per post.
        comment_count = conn.execute(
            "SELECT COUNT(*) as count FROM comments WHERE post_id = ?", (post["id"],)
        ).fetchone()["count"]
        posts_with_counts.append(
            {
                "id": post["id"],
                "title": post["title"],
                "author": post["author"],
                "likes": post["likes"],
                "comment_count": comment_count,
            }
        )

    conn.close()
    return render_template("home.html", posts=posts_with_counts)


@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db_connection()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    comments = conn.execute(
        "SELECT author, body FROM comments WHERE post_id = ? ORDER BY id ASC", (post_id,)
    ).fetchall()
    conn.close()

    # INTENTIONAL BUG 6: no not-found handling; non-existent post crashes in template rendering.
    _post_must_exist = post["id"]
    return render_template("post_detail.html", post=post, comments=comments)


@app.route("/search")
def search():
    query = request.args.get("q", "")
    conn = get_db_connection()

    # INTENTIONAL BUG 1: SQL injection vulnerability via f-string concatenation.
    sql = f"SELECT id, title, author, likes FROM posts WHERE title LIKE '%{query}%'"
    results = conn.execute(sql).fetchall()

    conn.close()
    return render_template("search.html", query=query, results=results)


@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        conn.close()

        # INTENTIONAL BUG 2: password is never checked for matching credentials.
        if user:
            session["username"] = user["username"]
            message = f"Logged in as {user['username']}"
        else:
            message = "User not found"

    return render_template("login.html", message=message)


@app.route("/like/<int:post_id>", methods=["POST"])
def like_post(post_id):
    conn = get_db_connection()
    post = conn.execute("SELECT likes FROM posts WHERE id = ?", (post_id,)).fetchone()
    conn.close()

    # INTENTIONAL BUG 7: like count is incremented in memory only and never saved.
    if post:
        _ = post["likes"] + 1

    return redirect(request.referrer or url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
