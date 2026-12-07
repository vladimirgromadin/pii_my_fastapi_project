# Отчёт: ToDo-сервис и сервис сокращения URL

Итоговое домашнее задание по дисциплине «Программная инженерия».

## Ссылки

| Что | Ссылка |
|---|---|
| Репозиторий GitHub (исходный код) | https://github.com/vladimirgromadin/pii_my_fastapi_project |
| Образ ToDo-сервиса (Docker Hub) | https://hub.docker.com/r/vgromadin/todo-service |
| Образ сервиса сокращения URL (Docker Hub) | https://hub.docker.com/r/vgromadin/shorturl-service |

Теги образов: `vgromadin/todo-service:latest`, `vgromadin/shorturl-service:latest`.

## Состав решения

- `todo_app/` — ToDo-сервис (CRUD задач, SQLite), порт 80 в контейнере.
- `shorturl_app/` — сервис сокращения URL (`POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}`, SQLite), порт 80 в контейнере.
- В каждой папке есть `main.py`, `requirements.txt`, `Dockerfile`.
- Данные хранятся в SQLite в томе `/app/data`.

## Запуск из Docker Hub

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d -p 8000:80 -v todo_data:/app/data vgromadin/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data vgromadin/shorturl-service:latest
```

Документация API: http://localhost:8000/docs и http://localhost:8001/docs.

## Проверка

- ToDo: `POST /items`, `GET /items`, `GET /items/{id}`, `PUT /items/{id}`, `DELETE /items/{id}`. Некорректные значения (пустой или `null` title) возвращают 422.
- Сокращение URL: `POST /shorten` возвращает короткую ссылку, `GET /{short_id}` делает редирект 307, `GET /stats/{short_id}` возвращает JSON с числом переходов.
- Данные сохраняются после `docker restart`, так как лежат в именованных томах.

Подробные инструкции по локальному запуску и сборке — в файле `README.md`.
