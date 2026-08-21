# ⚠️ ORGANIZER / JUDGE ONLY — do not share with participants

## BlogBase Answer Key

| # | Issue | File(s) | Correct Fix | Points |
|---|---|---|---|---|
| 1 | SQL injection | `app.py` (`search`) | Use `conn.execute("SELECT * FROM posts WHERE title LIKE ?", (f"%{query}%",))` | 3 |
| 2 | Broken auth | `app.py` (`login`) | Compare `user["password"] == password` (or better, use `werkzeug.security.check_password_hash` with hashed storage) | 3 |
| 3 | N+1 query | `app.py` (`index`) | Single query: `SELECT posts.*, COUNT(comments.id) as comment_count FROM posts LEFT JOIN comments ON comments.post_id = posts.id GROUP BY posts.id` | 2 |
| 4 | Stored XSS | `templates/post.html` | Remove `\|safe` filter: `{{ post.body }}` | 3 |
| 5 | No pagination | `app.py` (`index`) | Add `LIMIT`/`OFFSET` with a `page` query param | 2 |
| 6 | Missing post crashes | `app.py` (`post_detail`) | `if post is None: return render_template("404.html"), 404` (or abort(404)) | 2 |
| 7 | Like doesn't persist | `app.py` (`like_post`) | Actually run an `UPDATE posts SET likes = likes + 1 WHERE id = ?` and commit | 2 |
| 8 | No responsive layout | `static/style.css` | Add `@media (max-width: 600px) { ... }` | 2 |
| 9 | Low contrast | `static/style.css` `.search-form input` | Change `color`/`background` to meet contrast ratio (e.g. `color:#222; background:#fff;`) | 1 |
| 10 | Static title | `templates/*.html` | Use `{% block title %}` pattern in base.html, override per page | 1 |
| 11 | Typo class | `templates/base.html` | `loing-link` → `login-link` | 1 |
| 12 | Hardcoded year | `templates/base.html` | Pass `current_year` from Flask via `datetime.now().year`, or use Jinja `{{ moment... }}` — simplest: pass from route | 1 |

### 👻 Mystery Bug
**Location:** `seed.py` / `app.py` — comments are fetched by `post_id` but
there is no check that `post_id` in the URL actually matches an existing
post before inserting a comment (if a comment form is added later, or via
manual POST, comments could be attached to non-existent posts). For the
workshop, the intended "mystery" version is simpler: **the comment count
shown on the homepage doesn't match the number of comments actually shown
on the post detail page** if a post is deleted-then-recreated with the
same ID due to `AUTOINCREMENT` reuse edge cases — acceptable if a sharp
team notices comment IDs aren't validated against post existence at all.
(Adjust before event if you want a cleaner single hidden bug — e.g. plant
one extra unlisted bug intentionally, such as a missing `unique` constraint
allowing duplicate usernames on signup, since there's no signup route yet —
recommend adding: **duplicate comments can be submitted by double-clicking
the like button rapidly with no debounce**, and hide that as the mystery.)

**Total base points available:** 23 + Mystery (5) = up to 28 → scaled into
the 15-pt "issues closed" rubric bucket per team (see main scoring rubric).
