# Сервис сокращения URL: FastAPI + Uvicorn на порту 80
FROM python:3.12-slim

WORKDIR /app

# 1. Устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Копируем код сервиса
COPY main.py .

# 3. Каталог базы SQLite — подключается как именованный том (shorturl_data)
VOLUME /app/data

EXPOSE 80

# 4. Запускаем Uvicorn на порту 80
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "80"]
