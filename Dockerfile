FROM python:3.12-slim

WORKDIR /app

# Залежності окремим шаром: зміна коду не перевстановлюватиме пакети.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/

# Налаштування надходять через середовище; .env в образ не копіюємо.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Сервіс працюватиме від звичайного користувача, не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

# Порт сервісу та команда запуску.
EXPOSE 8000
CMD ["python", "-m", "app"]
