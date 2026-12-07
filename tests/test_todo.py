"""Тесты ToDo-сервиса: CRUD, валидация и сохранность данных в SQLite."""


def test_create_item_defaults(todo_client):
    r = todo_client.post("/items", json={"title": "Купить хлеб"})
    assert r.status_code == 201
    assert r.json() == {"id": 1, "title": "Купить хлеб", "description": None, "completed": False}


def test_create_item_with_description_and_completed(todo_client):
    r = todo_client.post(
        "/items", json={"title": "Сдать ДЗ", "description": "до пятницы", "completed": True}
    )
    assert r.status_code == 201
    assert r.json()["description"] == "до пятницы"
    assert r.json()["completed"] is True


def test_list_items_in_id_order(todo_client):
    todo_client.post("/items", json={"title": "первая"})
    todo_client.post("/items", json={"title": "вторая"})
    r = todo_client.get("/items")
    assert r.status_code == 200
    assert [item["title"] for item in r.json()] == ["первая", "вторая"]


def test_get_item_by_id(todo_client):
    todo_client.post("/items", json={"title": "задача"})
    r = todo_client.get("/items/1")
    assert r.status_code == 200
    assert r.json()["title"] == "задача"


def test_get_missing_item_returns_404(todo_client):
    r = todo_client.get("/items/999")
    assert r.status_code == 404
    assert r.json()["detail"] == "Задача не найдена"


def test_update_only_given_fields(todo_client):
    todo_client.post("/items", json={"title": "задача", "description": "описание"})
    r = todo_client.put("/items/1", json={"completed": True})
    assert r.status_code == 200
    assert r.json() == {"id": 1, "title": "задача", "description": "описание", "completed": True}


def test_update_description_to_null_is_allowed(todo_client):
    todo_client.post("/items", json={"title": "задача", "description": "описание"})
    r = todo_client.put("/items/1", json={"description": None})
    assert r.status_code == 200
    assert r.json()["description"] is None


def test_update_missing_item_returns_404(todo_client):
    r = todo_client.put("/items/999", json={"completed": True})
    assert r.status_code == 404


def test_update_title_null_is_rejected(todo_client):
    todo_client.post("/items", json={"title": "задача"})
    r = todo_client.put("/items/1", json={"title": None})
    assert r.status_code == 422


def test_update_completed_null_is_rejected(todo_client):
    todo_client.post("/items", json={"title": "задача"})
    r = todo_client.put("/items/1", json={"completed": None})
    assert r.status_code == 422


def test_create_empty_title_is_rejected(todo_client):
    r = todo_client.post("/items", json={"title": ""})
    assert r.status_code == 422


def test_create_title_too_long_is_rejected(todo_client):
    r = todo_client.post("/items", json={"title": "x" * 201})
    assert r.status_code == 422


def test_create_title_null_is_rejected(todo_client):
    r = todo_client.post("/items", json={"title": None})
    assert r.status_code == 422


def test_invalid_completed_type_is_rejected(todo_client):
    r = todo_client.post("/items", json={"title": "x", "completed": "maybe"})
    assert r.status_code == 422


def test_non_integer_id_is_rejected(todo_client):
    r = todo_client.get("/items/abc")
    assert r.status_code == 422


def test_delete_item(todo_client):
    todo_client.post("/items", json={"title": "задача"})
    r = todo_client.delete("/items/1")
    assert r.status_code == 200
    assert r.json() == {"status": "deleted", "id": 1}
    assert todo_client.get("/items/1").status_code == 404


def test_delete_missing_item_returns_404(todo_client):
    r = todo_client.delete("/items/999")
    assert r.status_code == 404


def test_data_persists_across_app_restart(tmp_path):
    from conftest import load_service

    first = load_service("todo_app", "todo_main_a", str(tmp_path))
    from fastapi.testclient import TestClient

    with TestClient(first.app) as client:
        client.post("/items", json={"title": "сохранится"})

    second = load_service("todo_app", "todo_main_b", str(tmp_path))
    with TestClient(second.app) as client:
        titles = [item["title"] for item in client.get("/items").json()]
    assert titles == ["сохранится"]
