"""
BlogBase - a small blog app used for Open Source Odyssey.
Run: python app.py  (visit http://localhost:5000)
"""
from flask import Flask, render_template, request, redirect, url_for, session, abort
import sqlite3
import os
import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "dev-secret-key"  # fine for the workshop, not for production

DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.context_processor
def inject_now():
    return {'now': datetime.datetime.now()}

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.route("/")
def index():
    page = request.args.get("page", 1, type=int)
    per_page = 10
    offset = (page - 1) * per_page

    conn = get_db()
    # Fixed N+1 query and added pagination
    query = """
        SELECT posts.*, COUNT(comments.id) AS comment_count
        FROM posts
        LEFT JOIN comments ON posts.id = comments.post_id
        GROUP BY posts.id
        ORDER BY posts.id DESC
        LIMIT ? OFFSET ?
    """
    posts = conn.execute(query, (per_page, offset)).fetchall()
    
    # Get total posts for pagination logic
    total_posts = conn.execute("SELECT COUNT(*) as c FROM posts").fetchone()["c"]
    total_pages = (total_posts + per_page - 1) // per_page
    
    conn.close()
    return render_template("index.html", posts=posts, page=page, total_pages=total_pages)

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db()
    post = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if post is None:
        abort(404)
        
    comments = conn.execute(
        "SELECT * FROM comments WHERE post_id = ? ORDER BY id ASC", (post_id,)
    ).fetchall()
    conn.close()
    return render_template("post.html", post=post, comments=comments)

@app.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    if "user" not in session:
        return redirect(url_for("login"))
    
    text = request.form.get("text", "").strip()
    if text:
        conn = get_db()
        conn.execute(
            "INSERT INTO comments (post_id, author, text) VALUES (?, ?, ?)",
            (post_id, session["user"], text)
        )
        conn.commit()
        conn.close()
    return redirect(url_for("post_detail", post_id=post_id))

@app.route("/search")
def search():
    query = request.args.get("q", "")
    conn = get_db()
    # Fixed SQL Injection by using parameterized query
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
        
        # Fixed broken auth - checking password hash
        if user and check_password_hash(user["password"], password):
            session["user"] = username
            return redirect(url_for("index"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("index"))

@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    conn = get_db()
    # Fixed bug: persisting likes to database
    conn.execute("UPDATE posts SET likes = likes + 1 WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("post_detail", post_id=post_id))

if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        from seed import seed_database
        seed_database()
    app.run(debug=True, port=5000)
