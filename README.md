# Review queue · Python and SQLite

[Java 17–21 implementation](java/) · [Compare two recorded runs](https://wbdevkz.github.io/java-backend-lab/#ReviewQueue)

A small code-review inbox for an open-source development platform. Two maintainers can pick work concurrently. Only one can claim an issue. Built with Codex.

## Run locally

Python 3.14 and SQLite 3.35+:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
flask --app app run
```

In a second terminal with a new database:

```sh
api=http://127.0.0.1:5000/reviews
curl -i --json '{"title":"Fix stale cache"}' "$api"
curl "$api?limit=10"
curl -i -X PUT -H 'If-Match: "1"' --json '{"reviewer":"alex"}' "$api/1/claim"
```

The claim returns version 2. Repeat the request with the original validator to see HTTP 412. A competing claim that loses the conditional update receives 409. Clients should refresh on either response. A missing precondition returns 428.

[Tests](test_app.py) race eight reviewers and remove an item between pages. The pending index and ID cursor avoid shifting offsets. The cursor is a live walk, not a frozen export. For production, derive reviewer identity from authentication, add repo-level permissions, use PostgreSQL and capture an audit log. This demo trusts local callers.
