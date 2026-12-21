from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_is_case_insensitive() -> None:
    storage.clear()
    client.post("/items", json={"title": "Alpha report"})
    client.post("/items", json={"title": "Beta report"})

    titles = [item["title"] for item in client.get("/items?q=aLpHa").json()]

    assert titles == ["Alpha report"]


def test_search_combines_with_status_filter() -> None:
    storage.clear()
    client.post("/items", json={"title": "Alpha new", "status": "new"})
    client.post("/items", json={"title": "Alpha done", "status": "done"})
    client.post("/items", json={"title": "Beta done", "status": "done"})

    titles = [item["title"] for item in client.get("/items?q=alpha&status=done").json()]

    assert titles == ["Alpha done"]


def test_empty_search_returns_all_items() -> None:
    storage.clear()
    client.post("/items", json={"title": "Alpha"})
    client.post("/items", json={"title": "Beta"})

    assert len(client.get("/items?q=").json()) == 2
