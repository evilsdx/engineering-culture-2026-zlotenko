from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_get_missing_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 404


def test_delete_missing_item_returns_404():
    storage.clear()

    response = client.delete("/items/999")

    assert response.status_code == 404
