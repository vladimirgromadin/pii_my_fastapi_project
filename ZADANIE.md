# Задание: два микросервиса на FastAPI

## 1. Исходное задание

Разработайте два микросервиса на базе FastAPI:

- **ToDo-сервис** — CRUD-операции для списка задач с хранением данных в SQLite.
- **Сервис сокращения URL (Short URL)** — создаёт короткие ссылки для длинных URL, перенаправляет по короткому идентификатору и предоставляет информацию о ссылке. Также хранит данные в SQLite.

Упакуйте оба сервиса в Docker-контейнеры, используя именованные Docker-тома для сохранения данных.

После успешного локального запуска залейте исходный код в публичный репозиторий на GitHub.

Соберите образы и опубликуйте их на Docker Hub.

## 2. Требования к сервисам

### Общие требования

- Каждый сервис — отдельное FastAPI-приложение.
- Сервисы должны иметь автоматическую документацию по адресу `/docs`.
- Данные должны храниться в SQLite. Файл базы данных должен находиться в директории, которая будет подключена как том при запуске контейнера.

### ToDo-сервис

Эндпоинты:

| Метод | Путь | Описание |
|---|---|---|
| `POST` | `/items` | создание задачи (`title`, `description?`, `completed=false`) |
| `GET` | `/items` | получение списка всех задач |
| `GET` | `/items/{item_id}` | получение задачи по ID |
| `PUT` | `/items/{item_id}` | обновление задачи по ID |
| `DELETE` | `/items/{item_id}` | удаление задачи |

- Все операции работают с базой SQLite.
- Таблица создаётся автоматически перед запуском, если её не существует.

### Сервис сокращения URL

Эндпоинты:

| Метод | Путь | Описание |
|---|---|---|
| `POST` | `/shorten` | принимает полный URL (JSON: `{"url": "…"}`) и возвращает короткую ссылку |
| `GET` | `/{short_id}` | перенаправляет на полный URL, если он существует |
| `GET` | `/stats/{short_id}` | возвращает JSON с информацией о полном URL |

- Данные о сокращённых ссылках (`short_id → full_url`) хранятся в SQLite.
- При запуске автоматически создаётся таблица.

## 3. Требования к Docker

- Для каждого сервиса нужно написать `Dockerfile`.
- Dockerfile должен:
  - установить зависимости (`pip install -r requirements.txt`);
  - скопировать код сервиса;
  - объявить `VOLUME /app/data` для хранения данных;
  - запускать Uvicorn-приложение на порту 80.

Запуск:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data <имя_образа_todo>
docker run -d -p 8001:80 -v shorturl_data:/app/data <имя_образа_shorturl>
```

`todo_data` и `shorturl_data` — заранее созданные именованные тома.

## 4. Проверка работоспособности

- **ToDo:** `POST /items`, `GET /items`; задачи сохраняются после перезапуска контейнера.
- **Сокращение ссылок:** `POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}`; данные сохраняются после перезапуска контейнера.

## 5. Загрузка кода на GitHub

- Публичный репозиторий (пример: `my-fastapi-project`).
- Исходный код обоих сервисов, каждый в своей директории (`todo_app`, `shorturl_app`).
- В репозитории есть `Dockerfile`, `requirements.txt`, `main.py` и другие нужные файлы.
- `README.md` с описанием запуска локально и через Docker.

## 6. Публикация образов на Docker Hub

```bash
docker build -t <ваш_логин_hub>/todo-service:latest todo_app/
docker build -t <ваш_логин_hub>/shorturl-service:latest shorturl_app/
docker login
docker push <ваш_логин_hub>/todo-service:latest
docker push <ваш_логин_hub>/shorturl-service:latest
```

После публикации образы запускаются на любом хосте с доступом к Docker Hub.

## 7. Чек-лист самопроверки

| Критерий выполнения задания | Отметка | Подтверждение |
|---|---|---|
| Реализованы ToDo-сервис и сервис сокращения ссылок на FastAPI | ✅ | `todo_app/main.py`, `shorturl_app/main.py`; тесты `tests/test_todo.py`, `tests/test_shorturl.py` (37 тестов) |
| Подключён SQLite для хранения данных | ✅ | Таблицы `items` и `links` создаются автоматически при старте; файлы БД в `DATA_DIR` |
| Написан Dockerfile для каждого сервиса | ✅ | `todo_app/Dockerfile`, `shorturl_app/Dockerfile` |
| Использованы тома для сохранения данных | ✅ | `todo_data` → `/app/data`, `shorturl_data` → `/app/data`; данные сохраняются после `docker restart` (тесты `test_data_survives_app_restart`, `test_links_survive_app_restart`; проверка вручную через `docker restart`) |
| Проведено тестирование локально через curl или `/docs` | ✅ | `scripts/smoke_test.sh` (14 проверок по HTTP против контейнеров); `/docs` отвечает 200 |
| Исходный код загружен на GitHub | ✅ | https://github.com/vladimirgromadin/pii_my_fastapi_project (публичный) |
| Собран и опубликован Docker-образ в Docker Hub | ✅ | https://hub.docker.com/r/vgromadin/todo-service, https://hub.docker.com/r/vgromadin/shorturl-service |
| В отчёте предоставлены ссылки на GitHub и Docker Hub. Документ прикреплён в ЛМС | ⚠️ | Ссылки в `REPORT.md`. Загрузка в ЛМС выполняется вручную |

## 8. Как проверить

```bash
# Установка зависимостей для тестов (поверх основных)
pip install -r todo_app/requirements.txt -r requirements-dev.txt

# Unit-тесты
python -m pytest tests -q

# Smoke-тест запущенных контейнеров (порты 8000 и 8001)
./scripts/smoke_test.sh
```

Тесты работают с временной базой в `tmp`, томы и рабочие данные не затрагиваются.
