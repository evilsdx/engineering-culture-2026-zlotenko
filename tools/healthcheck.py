"""Перевіряє, чи відповідає сервіс на /health."""

import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def main() -> int:
    if len(sys.argv) != 2:
        print(
            "Використання: python3 tools/healthcheck.py BASE_URL",
            file=sys.stderr,
        )
        return 2

    url = f"{sys.argv[1].rstrip('/')}/health"

    try:
        with urlopen(url, timeout=3) as response:
            if response.status == 200:
                print(f"OK: {url}")
                return 0

            print(f"Помилка: {url} повернув HTTP {response.status}", file=sys.stderr)
            return 1
    except (HTTPError, URLError, TimeoutError) as exc:
        print(f"Сервіс недоступний: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
