# my-fastapi-project

Итоговое домашнее задание по дисциплине «Программная инженерия».
Два микросервиса на **FastAPI** с хранением данных в **SQLite**, упакованные в Docker-контейнеры с именованными томами.

| Сервис | Каталог | Порт | Swagger-документация |
|---|---|---|---|
| ToDo — CRUD списка задач | `todo_app/` | 8000 | http://localhost:8000/docs |
| Short URL — сокращение ссылок | `shorturl_app/` | 8001 | http://localhost:8001/docs |

## Структура репозитория

```text
my-fastapi-project/
├── README.md
├── .gitignore
├── todo_app/             # ToDo-сервис
│   ├── main.py           # код приложения
│   ├── requirements.txt  # зависимости
│   └── Dockerfile
└── shorturl_app/         # сервис сокращения URL
    ├── main.py
    ├── requirements.txt
    └── Dockerfile
```

## API

### ToDo-сервис

| Метод | Эндпоинт | Описание |
|---|---|---|
| `POST` | `/items` | создать задачу: `{"title": "...", "description": "...", "completed": false}` |
| `GET` | `/items` | список всех задач |
| `GET` | `/items/{item_id}` | задача по ID |
| `PUT` | `/items/{item_id}` | обновить задачу (достаточно передать изменяемые поля) |
| `DELETE` | `/items/{item_id}` | удалить задачу |

### Сервис сокращения URL

| Метод | Эндпоинт | Описание |
|---|---|---|
| `POST` | `/shorten` | создать короткую ссылку: `{"url": "https://..."}` |
| `GET` | `/{short_id}` | редирект (HTTP 307) на полный URL |
| `GET` | `/stats/{short_id}` | JSON: полный URL, число переходов, дата создания |

Файл базы SQLite создаётся в подкаталоге `data/` внутри каталога сервиса (при запуске в Docker — `/app/data`, объявлен как `VOLUME`). Таблицы `items` и `links` создаются автоматически при старте приложения.

## Локальный запуск (без Docker)

Требуется Python 3.10+. Каждый сервис запускается в своём терминале:

```bash
# ToDo-сервис → http://localhost:8000/docs
cd todo_app
pip install -r requirements.txt
uvicorn main:app --port 8000

# Сервис сокращения URL → http://localhost:8001/docs
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --port 8001
```

## Сборка и запуск в Docker

```bash
# 1. Заранее создаём именованные тома
docker volume create todo_data
docker volume create shorturl_data

# 2. Собираем образы
docker build -t vgromadin/todo-service:latest todo_app/
docker build -t vgromadin/shorturl-service:latest shorturl_app/

# 3. Запускаем контейнеры
docker run -d -p 8000:80 -v todo_data:/app/data vgromadin/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data vgromadin/shorturl-service:latest
```

### Запуск готовых образов из Docker Hub (без сборки)

Образы опубликованы на Docker Hub:
- https://hub.docker.com/r/vgromadin/todo-service
- https://hub.docker.com/r/vgromadin/shorturl-service

```bash
docker volume create todo_data
docker volume create shorturl_data

docker pull vgromadin/todo-service:latest
docker pull vgromadin/shorturl-service:latest

docker run -d -p 8000:80 -v todo_data:/app/data vgromadin/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data vgromadin/shorturl-service:latest
```

## Проверка работы (curl)

```bash
# ToDo: создать задачу и работать со списком
curl -X POST http://localhost:8000/items -H "Content-Type: application/json" \
     -d '{"title": "Купить хлеб", "description": "2 буханки"}'
curl http://localhost:8000/items                 # список всех задач
curl http://localhost:8000/items/1               # задача по ID
curl -X PUT http://localhost:8000/items/1 -H "Content-Type: application/json" \
     -d '{"completed": true}'                    # обновить задачу
curl -X DELETE http://localhost:8000/items/1     # удалить задачу

# Short URL: создать короткую ссылку
curl -X POST http://localhost:8001/shorten -H "Content-Type: application/json" \
     -d '{"url": "https://example.com/very/long/address"}'
# → {"short_id":"aB3dEf9h","short_url":"http://localhost:8001/aB3dEf9h","url":"https://example.com/..."}

curl -i http://localhost:8001/aB3dEf9h           # редирект: HTTP/1.1 307 + заголовок location
curl http://localhost:8001/stats/aB3dEf9h        # информация о ссылке (URL, переходы, дата)
```

## Сохранность данных после перезапуска контейнера

База SQLite лежит в именованном томе, поэтому данные не теряются при перезапуске:

```bash
docker ps                            # смотрим ID (или имя) контейнера
docker restart <id_todo_контейнера>  # перезапускаем ToDo-сервис
curl http://localhost:8000/items     # созданные ранее задачи на месте
```
