from concurrent.futures import ThreadPoolExecutor
import pytest
from app import create_app


@pytest.fixture
def app(tmp_path):
    instance = create_app(tmp_path / "reviews")
    for title in ("fix", "docs", "cleanup"):
        assert instance.test_client().post("/reviews", json={"title": title}).status_code == 201
    return instance


def claim(app, name):
    return app.test_client().put("/reviews/1/claim", headers={"If-Match": '"1"'}, json={"reviewer": name})


def test_single_owner(app):
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda i: claim(app, str(i)), range(8)))
    assert sum(r.status_code == 200 for r in results) == 1
    assert {r.status_code for r in results} <= {200, 409, 412}
    assert claim(app, "late").status_code == 412


def test_removing_first_does_not_skip_second(app):
    c = app.test_client()
    cursor = c.get("/reviews?limit=1").json["next"]
    assert cursor == 1
    assert claim(app, "alex").headers["ETag"] == '"2"'
    page = c.get(f"/reviews?after={cursor}").json
    assert [r["id"] for r in page["items"]] == [2, 3]
    assert page["next"] is None


def test_invalid(app):
    c = app.test_client()
    assert c.get("/reviews?limit=-1").status_code == 400
    assert c.post("/reviews", json={"title": " "}).status_code == 400
    assert c.put("/reviews/2/claim", json={"reviewer": "x"}).status_code == 428
