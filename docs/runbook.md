# Runbook

## Як запустити

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/evilsdx/engineering-culture-2026-zlotenko:v0.1.1

- Запуск із логом: `APP_ENV=local make run > service.log 2>&1`; запити записуються у `service.log` у JSON-форматі.
- Перевірка стану: `curl -fsS http://127.0.0.1:8000/health`.

## Відповіді HTTP 500 на GET /items

1. Перевір, чи сервіс відповідає:

   ```bash
   python3 tools/healthcheck.py http://127.0.0.1:8000