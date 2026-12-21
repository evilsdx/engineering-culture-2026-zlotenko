from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses() -> None:
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item(tmp_path, monkeypatch) -> None:
    storage.clear()
    monkeypatch.setattr(reports, "EXPORT_DIR", str(tmp_path))

    created = client.post("/items", json={"title": "CSV перевірка"})
    assert created.status_code == 201

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.text.splitlines()[0] == "id,title,status,created_at"
    assert "CSV перевірка" in response.text
    assert (tmp_path / "items.csv").read_text(encoding="utf-8")


def test_export_rejects_path_traversal(tmp_path, monkeypatch) -> None:
    storage.clear()
    export_dir = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(export_dir))

    response = client.get(
        "/reports/export.csv",
        params={"filename": "../outside.csv"},
    )

    assert response.status_code == 400
    assert not (tmp_path / "outside.csv").exists()
