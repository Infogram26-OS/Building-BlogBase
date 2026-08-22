"""Create blog.db with sample posts, comments, and users."""

import os
import sqlite3

from werkzeug.security import generate_password_hash


DB_PATH = os.path.join(os.path.dirname(__file__), "blog.db")


def seed_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            author TEXT NOT NULL,
            likes INTEGER NOT NULL DEFAULT 0 CHECK(likes >= 0)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            FOREIGN KEY (post_id)
                REFERENCES posts(id)
                ON DELETE CASCADE
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """
    )

    posts = [
        (
            "Welcome to BlogBase",
            "This is our very first post. Glad to have you here!",
            "admin",
            4,
        ),
        (
            "Why Open Source Matters",
            "Open source software powers most of the modern internet.",
            "priya",
            12,
        ),
        (
            "Getting Started with Flask",
            "Flask is a lightweight Python web framework, great for small apps.",
            "arjun",
            7,
        ),
        (
            "SQLite for Beginners",
            "SQLite is a simple file-based database, perfect for small projects.",
            "priya",
            3,
        ),
        (
            "Five Tips for New Contributors",
            "Read the code first. Ask questions. Start small. Test your changes. Write clear commits.",
            "admin",
            9,
        ),
    ]

    cursor.executemany(
        """
        INSERT INTO posts (title, body, author, likes)
        VALUES (?, ?, ?, ?)
        """,
        posts,
    )

    comments = [
        (1, "arjun", "Excited to be here!"),
        (1, "priya", "Looking forward to more posts."),
        (2, "arjun", "Totally agree, open source changed my career."),
        (3, "priya", "Great intro, thanks!"),
    ]

    cursor.executemany(
        """
        INSERT INTO comments (post_id, author, text)
        VALUES (?, ?, ?)
        """,
        comments,
    )

    users = [
        ("admin", "admin123"),
        ("priya", "priya123"),
        ("arjun", "arjun123"),
    ]

    hashed_users = [
        (username, generate_password_hash(password))
        for username, password in users
    ]

    cursor.executemany(
        """
        INSERT INTO users (username, password)
        VALUES (?, ?)
        """,
        hashed_users,
    )

    conn.commit()
    conn.close()

    print("Database seeded at", DB_PATH)


if __name__ == "__main__":
    seed_database()
