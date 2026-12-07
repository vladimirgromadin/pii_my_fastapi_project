"""Общие фикстуры: каждый сервис загружается отдельно с временной базой SQLite.

Модули называются main.py в обоих сервисах, поэтому загружаем их по пути,
а не через обычный import. DATA_DIR задаётся до загрузки, чтобы БД не попала в тома.
"""
import importlib.util
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent


def load_service(service_dir: str, module_name: str, data_dir: str):
    """Загружает main.py сервиса из service_dir с базой в data_dir."""
    os.environ["DATA_DIR"] = data_dir
    spec = importlib.util.spec_from_file_location(module_name, ROOT / service_dir / "main.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def todo_client(tmp_path):
    module = load_service("todo_app", "todo_main", str(tmp_path))
    with TestClient(module.app) as client:
        yield client


@pytest.fixture
def shorturl_client(tmp_path):
    module = load_service("shorturl_app", "shorturl_main", str(tmp_path))
    with TestClient(module.app, follow_redirects=False) as client:
        yield client
