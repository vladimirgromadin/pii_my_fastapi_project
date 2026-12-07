"""ToDo-сервис: CRUD-операции над списком задач, хранение в SQLite.

Файл базы данных лежит в каталоге DATA_DIR (переменная окружения) или в ./data
рядом с main.py. В контейнере это /app/data — каталог, подключаемый как
именованный Docker-том, поэтому данные переживают перезапуск контейнера.
"""
import os
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

DATA_DIR = os.getenv("DATA_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "todo.db")

app = FastAPI(title="ToDo Service", description="CRUD-сервис списка задач (FastAPI + SQLite)")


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
    CREATE TABLE IF NOT EXISTS items (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        title       TEXT    NOT NULL,
        description TEXT,
        completed   INTEGER NOT NULL DEFAULT 0
    )
    """
)


class ItemCreate(BaseModel):
    """Тело POST /items: title обязателен, description и completed опциональны."""

    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    completed: bool = False


class ItemUpdate(BaseModel):
    """Тело PUT /items/{item_id}: достаточно передать только изменяемые поля.

    Поля title и completed в базе NOT NULL, поэтому явный null для них отклоняется (422).
    """

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    completed: bool | None = None

    @field_validator("title", "completed")
    @classmethod
    def forbid_null(cls, value):
        # валидатор не вызывается для значения по умолчанию None, только для явно переданного null
        if value is None:
            raise ValueError("поле не может быть null")
        return value


def as_item(row: sqlite3.Row) -> dict:
    """Преобразует строку таблицы в JSON-представление задачи."""
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.post("/items", status_code=201, summary="Создать задачу")
def create_item(item: ItemCreate):
    new_id = db(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, int(item.completed)),
    )
    return as_item(db("SELECT * FROM items WHERE id = ?", (new_id,), fetch="one"))


@app.get("/items", summary="Список всех задач")
def list_items():
    return [as_item(row) for row in db("SELECT * FROM items ORDER BY id", fetch="all")]


@app.get("/items/{item_id}", summary="Получить задачу по ID")
def get_item(item_id: int):
    row = db("SELECT * FROM items WHERE id = ?", (item_id,), fetch="one")
    if row is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return as_item(row)


@app.put("/items/{item_id}", summary="Обновить задачу")
def update_item(item_id: int, patch: ItemUpdate):
    current = db("SELECT * FROM items WHERE id = ?", (item_id,), fetch="one")
    if current is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    # объединяем текущие значения задачи с переданными полями
    merged = {**as_item(current), **patch.model_dump(exclude_unset=True)}
    db(
        "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
        (merged["title"], merged["description"], int(merged["completed"]), item_id),
    )
    return merged


@app.delete("/items/{item_id}", summary="Удалить задачу")
def delete_item(item_id: int):
    row = db("SELECT * FROM items WHERE id = ?", (item_id,), fetch="one")
    if row is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    db("DELETE FROM items WHERE id = ?", (item_id,))
    return {"status": "deleted", "id": item_id}
