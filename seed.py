import sqlite3


def seed_database(db_path: str = "blog.db") -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            author TEXT NOT NULL,
            likes INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            body TEXT NOT NULL,
            FOREIGN KEY (post_id) REFERENCES posts(id)
        );
        """
    )

    users = [
        ("alice", "alice123"),
        ("bob", "bob123"),
        ("charlie", "charlie123"),
    ]

    posts = [
        ("Welcome to BlogBase", "<p>This is the very first post in BlogBase.</p>", "Alice", 4),
        ("Workshop Day 1", "<p>Today we set up Flask and SQLite together.</p>", "Bob", 2),
        ("Open Source Tips", "<p>Start small, submit PRs, and ask good questions.</p>", "Charlie", 8),
        ("Debugging Stories", "<p>I once fixed a bug by reading the stack trace carefully.</p>", "Alice", 1),
        ("Final Thoughts", "<p>Thanks for joining this college workshop!</p>", "Bob", 5),
    ]

    comments = [
        (1, "Student1", "Great intro post!"),
        (1, "Student2", "Looking forward to learning more."),
        (2, "Student3", "Flask is easier than I expected."),
        (2, "Student4", "SQLite setup was quick."),
        (3, "Student5", "Useful advice, thanks!"),
        (4, "Student1", "Debugging is hard but fun."),
        (5, "Student2", "Great workshop overall."),
    ]

    cur.executemany("INSERT INTO users (username, password) VALUES (?, ?)", users)
    cur.executemany("INSERT INTO posts (title, body, author, likes) VALUES (?, ?, ?, ?)", posts)
    cur.executemany("INSERT INTO comments (post_id, author, body) VALUES (?, ?, ?)", comments)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    seed_database()
