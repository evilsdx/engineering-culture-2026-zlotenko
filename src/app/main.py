"""HTTP-шар сервісу."""

import json
import logging
import math
import time
import uuid
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router


class JsonFormatter(logging.Formatter):
    """Форматує записи застосунку як JSON."""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", record.getMessage()),
        }

        for field in (
            "request_id",
            "method",
            "path",
            "status",
            "duration_ms",
            "exception_type",
            "item_id",
            "app_name",
            "app_env",
        ):
            value = getattr(record, field, None)
            if value is not None:
                payload[field] = value

        return json.dumps(payload, ensure_ascii=False)


logger = logging.getLogger("app")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)


requests_total = 0
errors_total = 0
status_codes: dict[str, int] = {}
durations_ms: list[float] = []

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

logger.info(
    "service.start",
    extra={
        "event": "service.start",
        "app_name": settings.app_name,
        "app_env": settings.app_env,
    },
)

app.include_router(summary_router)
app.include_router(reports_router)


@app.middleware("http")
async def log_requests(request: Request, call_next) -> Response:
    global requests_total, errors_total

    request_id = uuid.uuid4().hex
    started_at = time.perf_counter()
    status_code = 500
    exception_type = None

    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as exc:
        exception_type = type(exc).__name__
        raise
    finally:
        duration_ms = round((time.perf_counter() - started_at) * 1000, 2)

        requests_total += 1
        if status_code >= 500:
            errors_total += 1

        code = str(status_code)
        status_codes[code] = status_codes.get(code, 0) + 1
        durations_ms.append(duration_ms)

        if status_code < 400:
            level = logging.INFO
        elif status_code < 500:
            level = logging.WARNING
        else:
            level = logging.ERROR

        logger.log(
            level,
            "request",
            extra={
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": status_code,
                "duration_ms": duration_ms,
                "exception_type": exception_type,
            },
        )


@app.get("/metrics")
def get_metrics() -> dict[str, object]:
    sorted_durations = sorted(durations_ms)
    p95_index = max(0, math.ceil(0.95 * len(sorted_durations)) - 1)
    duration_ms_p95 = round(sorted_durations[p95_index], 2) if sorted_durations else 0

    return {
        "requests_total": requests_total,
        "errors_total": errors_total,
        "status_codes": status_codes.copy(),
        "duration_ms_p95": duration_ms_p95,
    }


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
    q: str | None = None,
) -> list[Item]:
    items = storage.list_all()

    if status is not None:
        items = [item for item in items if item.status == status]

    query = q.strip().casefold() if q else ""
    if query:
        items = [item for item in items if query in item.title.casefold()]

    newest_first = sort.startswith("-")
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(
            status_code=422,
            detail="Сортувати можна лише за created_at",
        )

    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    logger.info(
        "item.created",
        extra={"event": "item.created", "item_id": item.id},
    )
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
