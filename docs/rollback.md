# Відкат 0.1.1 на 0.1.0

## Що сталось

Запуск `v0.1.1` без `APP_ENV` завершився помилкою:

```text
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 675, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

Рядок `RuntimeError` показав причину: контейнеру не передали `APP_ENV`.

## Що зробили

Спершу порт `8000` був зайнятий попереднім контейнером. Після зупинки зайвого контейнера запустили робочу версію `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/evilsdx/engineering-culture-2026-zlotenko:v0.1.0
```

Перевірили її:

```bash
curl http://127.0.0.1:8000/health
```

Відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

Від першої спроби запуску `v0.1.1` о 16:39:45 до успішної перевірки о 16:41:49 минуло 2 хвилини 4 секунди. Від запуску `v0.1.0` о 16:41:25 до відповіді `/health` минуло 24 секунди.

## Що далі

`v0.1.1` запускається, якщо передати конфігурацію:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/evilsdx/engineering-culture-2026-zlotenko:v0.1.1
```

У README вказана ця перевірена команда запуску.

## Що зробили б інакше

Перед запуском нової версії перевірили б, чи вільний порт `8000`, і зупинили б попередній контейнер. У README та інструкціях розгортання одразу вказали б обов’язкову змінну `APP_ENV`.