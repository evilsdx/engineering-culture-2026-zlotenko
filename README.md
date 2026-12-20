[![CI](https://github.com/evilsdx/engineering-culture-2026-zlotenko/actions/workflows/ci.yml/badge.svg)](https://github.com/evilsdx/engineering-culture-2026-zlotenko/actions/workflows/ci.yml)

# Черга на консультацію

Черга на консультацію — вебсервіс для людей, які хочуть подати заявку на консультацію, та консультанта, який переглядає чергу. Користувач може створити заявку, побачити її у списку й відкрити окремий запис. У кожної заявки є назва, опис і статус. Для прикладів використовуються лише вигадані дані.

## Що потрібно

- Python 3.12 або новіший
- GNU Make
- Docker потрібен для збирання образу й запуску контейнера

На Windows можна працювати в GitHub Codespaces: на сторінці репозиторію вибери **Code → Codespaces → Create codespace on main**.

## Як запустити

```bash
git clone https://github.com/evilsdx/engineering-culture-2026-zlotenko.git
cd engineering-culture-2026-zlotenko
make run

Перевірки запускаються командами `make test` і `make lint`. Налаштування можна зберегти у файлі `.env`; не додавай його до Git.