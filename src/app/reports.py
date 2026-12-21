"""Звіти за записами: зведення за статусами і експорт у CSV."""

import csv
import io
from collections import Counter
from pathlib import Path

from fastapi import APIRouter, HTTPException, Response

from app.models import Item
from app.storage import storage

router = APIRouter(prefix="/reports")

FIELDS = ("id", "title", "status", "created_at")
EXPORT_DIR = "exports"


def _as_row(item: Item) -> list[str]:
    return [str(item.id), item.title, item.status.value, item.created_at.isoformat()]


def build_csv(items: list[Item]) -> str:
    """Збирає CSV: рядок заголовків і по рядку на запис."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(FIELDS)
    for item in items:
        writer.writerow(_as_row(item))
    return buffer.getvalue()


@router.get("/summary")
def summary() -> dict[str, int]:
    return dict(Counter(item.status.value for item in storage.list_all()))


@router.get("/export.csv")
def export_csv(filename: str = "items.csv") -> Response:
    """Віддає CSV і лишає копію у теці експорту."""
    if (
        filename in {"", ".", ".."}
        or Path(filename).is_absolute()
        or "/" in filename
        or "\\" in filename
    ):
        raise HTTPException(status_code=400, detail="Некоректне ім'я файлу")

    content = build_csv(storage.list_all())
    export_dir = Path(EXPORT_DIR).resolve()
    export_dir.mkdir(parents=True, exist_ok=True)
    target = (export_dir / filename).resolve()

    if target.parent != export_dir:
        raise HTTPException(status_code=400, detail="Некоректний шлях файлу")

    with target.open("w", encoding="utf-8", newline="") as handle:
        handle.write(content)

    return Response(content=content, media_type="text/csv")
