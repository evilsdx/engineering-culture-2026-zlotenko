from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Перший запис", "description": "Початковий опис"},
    )
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_item_can_be_partially_updated():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Початкова назва", "description": "Початковий опис"},
    )
    item_id = created.json()["id"]

    updated = client.patch(
        f"/items/{item_id}",
        json={"title": "Нова назва", "status": "in_progress"},
    )

    assert updated.status_code == 200
    assert updated.json()["title"] == "Нова назва"
    assert updated.json()["description"] == "Початковий опис"
    assert updated.json()["status"] == "in_progress"

    description_update = client.patch(
        f"/items/{item_id}",
        json={"description": "Новий опис"},
    )

    assert description_update.status_code == 200
    assert description_update.json()["title"] == "Нова назва"
    assert description_update.json()["description"] == "Новий опис"
    assert description_update.json()["status"] == "in_progress"


def test_updating_missing_item_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"title": "Нова назва"})

    assert response.status_code == 404


def test_deleting_item_returns_204_and_removes_it():
    storage.clear()

    created = client.post("/items", json={"title": "Заявка для видалення"})
    item_id = created.json()["id"]

    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == []


def test_repeated_delete_returns_404():
    storage.clear()

    created = client.post("/items", json={"title": "Заявка для видалення"})
    item_id = created.json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.delete(f"/items/{item_id}").status_code == 404


def test_description_over_2000_characters_is_rejected():
    storage.clear()
    long_description = "x" * 2001

    created = client.post(
        "/items",
        json={"title": "Заявка", "description": long_description},
    )
    assert created.status_code == 422

    item = client.post("/items", json={"title": "Заявка"})
    item_id = item.json()["id"]

    updated = client.patch(
        f"/items/{item_id}",
        json={"description": long_description},
    )
    assert updated.status_code == 422
