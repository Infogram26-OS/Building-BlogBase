# BlogBase

BlogBase is a small Flask + SQLite blog application for a college open-source workshop.

## Run locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the app:
   ```bash
   python app.py
   ```

On first launch, `blog.db` is created and seeded automatically with sample users, posts, and comments.

## Features

- Homepage listing blog posts with title, author, likes, and comment count
- Post detail page with full body and comments
- Search page for post titles
- Login form
- Like button per post
- Basic CSS styling with navbar and footer
