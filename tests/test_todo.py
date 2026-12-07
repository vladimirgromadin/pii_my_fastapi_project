"""Тесты ToDo-сервиса: документация, CRUD, валидация входных данных, сохранность данных."""
import pytest

NEW_ITEM = {"title": "Купить хлеб", "description": "2 буханки"}


def create(client, payload=None):
    """Создаёт задачу и возвращает JSON-ответ."""
    response = client.post("/items", json=payload or NEW_ITEM)
    assert response.status_code == 201, response.text
    return response.json()


# --- документация ---------------------------------------------------------


def test_swagger_docs_available(todo):
    assert todo.get("/docs").status_code == 200


# --- создание -------------------------------------------------------------


def test_create_sets_defaults(todo):
    item = create(todo, {"title": "Купить хлеб"})
    assert item == {"id": 1, "title": "Купить хлеб", "description": None, "completed": False}


def test_create_keeps_given_fields(todo):
    item = create(todo, {"title": "Сдать ДЗ", "description": "до пятницы", "completed": True})
    assert item["description"] == "до пятницы"
    assert item["completed"] is True


def test_ids_are_not_reused_after_delete(todo):
    create(todo)
    todo.delete("/items/1")
    assert create(todo)["id"] == 2


# --- чтение ---------------------------------------------------------------


def test_list_is_empty_on_fresh_db(todo):
    response = todo.get("/items")
    assert response.status_code == 200
    assert response.json() == []


def test_list_returns_items_in_id_order(todo):
    create(todo, {"title": "первая"})
    create(todo, {"title": "вторая"})
    titles = [item["title"] for item in todo.get("/items").json()]
    assert titles == ["первая", "вторая"]


def test_get_existing_item(todo):
    create(todo)
    response = todo.get("/items/1")
    assert response.status_code == 200
    assert response.json()["title"] == NEW_ITEM["title"]


def test_get_missing_item_returns_404(todo):
    response = todo.get("/items/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Задача не найдена"


# --- обновление -----------------------------------------------------------


def test_update_changes_only_given_fields(todo):
    create(todo)
    response = todo.put("/items/1", json={"completed": True})
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "title": NEW_ITEM["title"],
        "description": NEW_ITEM["description"],
        "completed": True,
    }


def test_update_description_to_null_is_allowed(todo):
    create(todo)
    response = todo.put("/items/1", json={"description": None})
    assert response.status_code == 200
    assert response.json()["description"] is None


def test_update_with_empty_body_keeps_item(todo):
    create(todo)
    response = todo.put("/items/1", json={})
    assert response.status_code == 200
    assert response.json()["title"] == NEW_ITEM["title"]


def test_update_missing_item_returns_404(todo):
    response = todo.put("/items/999", json={"completed": True})
    assert response.status_code == 404


# --- удаление -------------------------------------------------------------


def test_delete_existing_item(todo):
    create(todo)
    response = todo.delete("/items/1")
    assert response.status_code == 200
    assert response.json() == {"status": "deleted", "id": 1}
    assert todo.get("/items/1").status_code == 404


def test_delete_missing_item_returns_404(todo):
    assert todo.delete("/items/999").status_code == 404


# --- валидация -----------------------------------------------------------


@pytest.mark.parametrize(
    "payload",
    [
        {"title": ""},  # пустой title
        {"title": "x" * 201},  # длиннее 200 символов
        {"title": None},  # title обязателен и не может быть null
        {"title": "ok", "completed": "maybe"},  # completed не булево
    ],
    ids=["empty-title", "too-long-title", "null-title", "bad-completed"],
)
def test_create_rejects_invalid_payload(todo, payload):
    assert todo.post("/items", json=payload).status_code == 422


@pytest.mark.parametrize(
    "payload",
    [
        {"title": None},  # NOT NULL в базе, раньше давало 500
        {"completed": None},  # NOT NULL в базе, раньше давало 500
        {"title": ""},
        {"title": "x" * 201},
    ],
    ids=["null-title", "null-completed", "empty-title", "too-long-title"],
)
def test_update_rejects_invalid_payload(todo, payload):
    create(todo)
    assert todo.put("/items/1", json=payload).status_code == 422


def test_non_integer_id_is_rejected(todo):
    assert todo.get("/items/abc").status_code == 422


# --- сохранность данных ---------------------------------------------------


def test_data_survives_app_restart(load_service):
    _, first = load_service("todo_app")
    with first:
        create(first)

    _, second = load_service("todo_app")
    with second:
        assert [item["title"] for item in second.get("/items").json()] == [NEW_ITEM["title"]]
