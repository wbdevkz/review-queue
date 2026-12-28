"""Small review inbox with optimistic claims and stable keyset pagination."""
import sqlite3
from flask import Flask, request, g, abort


def create_app(path="reviews.db"):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 8192

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close(_):
        if "db" in g:
            g.db.close()

    with app.app_context():
        db().executescript("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL, reviewer TEXT, version INTEGER DEFAULT 1
        );
        CREATE INDEX IF NOT EXISTS pending ON reviews(id) WHERE reviewer IS NULL;
        """)

    def field(name):
        data = request.get_json()
        value = data.get(name) if isinstance(data, dict) else None
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= 150:
            abort(400)
        return value.strip()

    @app.post("/reviews")
    def submit():
        title = field("title")
        with db() as con:
            row = con.execute("INSERT INTO reviews(title) VALUES (?) RETURNING *", (title,)).fetchone()
        return dict(row), 201, {"ETag": '"1"'}

    @app.get("/reviews")
    def pending():
        try:
            after = int(request.args.get("after", "0"))
            limit = int(request.args.get("limit", "20"))
        except ValueError:
            abort(400)
        if not 0 <= after < 2**63 or not 1 <= limit <= 100:
            abort(400)
        rows = db().execute(
            "SELECT * FROM reviews WHERE reviewer IS NULL AND id > ? ORDER BY id LIMIT ?",
            (after, limit + 1)).fetchall()
        return {"items": [dict(row) for row in rows[:limit]],
                "next": rows[limit - 1]["id"] if len(rows) > limit else None}

    @app.put("/reviews/<int:item>/claim")
    def claim(item):
        reviewer = field("reviewer")
        if item >= 2**63:
            abort(404)
        if not request.if_match:
            abort(428)
        with db() as con:
            current = con.execute("SELECT version FROM reviews WHERE id=?", (item,)).fetchone()
            if not current:
                abort(404)
            version = current["version"]
            if not request.if_match.contains(str(version)):
                abort(412)
            row = con.execute("""
                UPDATE reviews SET reviewer=?, version=version+1
                WHERE id=? AND version=? AND reviewer IS NULL RETURNING *
                """, (reviewer, item, version)).fetchone()
            if not row:
                abort(409)
        return dict(row), 200, {"ETag": f'"{version + 1}"'}

    return app
