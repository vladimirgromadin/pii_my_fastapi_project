"""Сервис сокращения URL: короткие ссылки, редирект и статистика, хранение в SQLite.

Файл базы данных лежит в каталоге DATA_DIR (переменная окружения) или в ./data
рядом с main.py. В контейнере это /app/data — каталог, подключаемый как
именованный Docker-том, поэтому данные переживают перезапуск контейнера.
"""
import os
import secrets
import sqlite3
import string

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

DATA_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")

ALPHABET = string.ascii_letters + string.digits  # 62 символа: A-Z, a-z, 0-9
SHORT_ID_LEN = 8

app = FastAPI(title="Short URL Service", description="Сервис сокращения ссылок (FastAPI + SQLite)")


def db(query: str, params: tuple = (), *, fetch: str | None = None):
    """Выполняет SQL-запрос. fetch='one'/'all' — вернуть строку/список строк, иначе lastrowid."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(query, params)
        conn.commit()
        if fetch == "one":
            return cur.fetchone()
        if fetch == "all":
            return cur.fetchall()
        return cur.lastrowid
    finally:
        conn.close()


# Таблица создаётся автоматически перед запуском, если её не существует
db(
    """
    CREATE TABLE IF NOT EXISTS links (
        short_id   TEXT PRIMARY KEY,
        url        TEXT NOT NULL,
        clicks     INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL DEFAULT (datetime('now'))
    )
    """
)


class URLRequest(BaseModel):
    """Тело POST /shorten: {"url": "https://..."}."""

    url: HttpUrl


def new_short_id() -> str:
    """Генерирует уникальный короткий идентификатор из 62-символьного алфавита."""
    while True:
        short_id = "".join(secrets.choice(ALPHABET) for _ in range(SHORT_ID_LEN))
        if db("SELECT 1 FROM links WHERE short_id = ?", (short_id,), fetch="one") is None:
            return short_id


@app.post("/shorten", status_code=201, summary="Создать короткую ссылку")
def shorten(body: URLRequest, request: Request):
    short_id = new_short_id()
    db("INSERT INTO links (short_id, url) VALUES (?, ?)", (short_id, str(body.url)))
    return {
        "short_id": short_id,
        "short_url": f"{request.base_url}{short_id}",  # ссылка с адресом текущего хоста
        "url": str(body.url),
    }


@app.get("/stats/{short_id}", summary="Информация о ссылке (JSON)")
def stats(short_id: str):
    row = db("SELECT * FROM links WHERE short_id = ?", (short_id,), fetch="one")
    if row is None:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    return {
        "short_id": row["short_id"],
        "url": row["url"],
        "clicks": row["clicks"],
        "created_at": row["created_at"],
    }


@app.get("/{short_id}", summary="Редирект на полный URL")
def redirect(short_id: str):
    row = db("SELECT * FROM links WHERE short_id = ?", (short_id,), fetch="one")
    if row is None:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    db("UPDATE links SET clicks = clicks + 1 WHERE short_id = ?", (short_id,))
    return RedirectResponse(url=row["url"], status_code=307)
