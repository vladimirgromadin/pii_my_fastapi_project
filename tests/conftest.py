"""Общие фикстуры для тестов обоих сервисов.

Каждый сервис — это main.py в своей папке, и имена модулей совпадают,
поэтому main.py загружается по пути через importlib. База SQLite создаётся
во временной папке (tmp_path), а DATA_DIR откатывается после каждого теста
через monkeypatch, так что рабочие тома и окружение не затрагиваются.
"""
import importlib.util
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def load_service(tmp_path, monkeypatch):
    """Возвращает функцию load_service(service_dir) -> (module, client).

    Каждый вызов загружает свежую копию main.py с базой в одной и той же
    временной папке, поэтому его можно вызывать дважды, чтобы проверить
    сохранность данных после «перезапуска» приложения.
    """
    counter = {"n": 0}

    def _load(service_dir: str, follow_redirects: bool = True):
        counter["n"] += 1
        monkeypatch.setenv("DATA_DIR", str(tmp_path))
        spec = importlib.util.spec_from_file_location(
            f"{service_dir}_main_{counter['n']}", ROOT / service_dir / "main.py"
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        client = TestClient(module.app, follow_redirects=follow_redirects)
        return module, client

    return _load


@pytest.fixture
def todo(load_service):
    """Клиент ToDo-сервиса, база пустая."""
    _, client = load_service("todo_app")
    with client:
        yield client


@pytest.fixture
def shorturl(load_service):
    """Клиент сервиса сокращения URL, база пустая. Редиректы не следуем."""
    _, client = load_service("shorturl_app", follow_redirects=False)
    with client:
        yield client
