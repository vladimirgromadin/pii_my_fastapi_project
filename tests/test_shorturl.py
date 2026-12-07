"""Тесты сервиса сокращения URL: создание, редирект, статистика и сохранность данных."""


def test_shorten_returns_short_id_and_url(shorturl_client):
    r = shorturl_client.post("/shorten", json={"url": "https://example.com/a"})
    assert r.status_code == 201
    body = r.json()
    assert len(body["short_id"]) == 8
    assert body["short_url"].endswith("/" + body["short_id"])
    assert body["url"] == "https://example.com/a"


def test_shorten_rejects_invalid_url(shorturl_client):
    r = shorturl_client.post("/shorten", json={"url": "not a url"})
    assert r.status_code == 422


def test_shorten_rejects_javascript_scheme(shorturl_client):
    r = shorturl_client.post("/shorten", json={"url": "javascript:alert(1)"})
    assert r.status_code == 422


def test_redirect_returns_307_to_original_url(shorturl_client):
    short_id = shorturl_client.post("/shorten", json={"url": "https://example.com/b"}).json()["short_id"]
    r = shorturl_client.get(f"/{short_id}")
    assert r.status_code == 307
    assert r.headers["location"] == "https://example.com/b"


def test_redirect_unknown_id_returns_404(shorturl_client):
    r = shorturl_client.get("/AAAAAAAA")
    assert r.status_code == 404


def test_stats_counts_clicks(shorturl_client):
    short_id = shorturl_client.post("/shorten", json={"url": "https://example.com/c"}).json()["short_id"]
    shorturl_client.get(f"/{short_id}")
    shorturl_client.get(f"/{short_id}")
    r = shorturl_client.get(f"/stats/{short_id}")
    assert r.status_code == 200
    body = r.json()
    assert body["short_id"] == short_id
    assert body["url"] == "https://example.com/c"
    assert body["clicks"] == 2
    assert "created_at" in body


def test_stats_unknown_id_returns_404(shorturl_client):
    r = shorturl_client.get("/stats/AAAAAAAA")
    assert r.status_code == 404


def test_links_persist_across_app_restart(tmp_path):
    from fastapi.testclient import TestClient

    from conftest import load_service

    first = load_service("shorturl_app", "shorturl_main_a", str(tmp_path))
    with TestClient(first.app, follow_redirects=False) as client:
        short_id = client.post("/shorten", json={"url": "https://example.com/d"}).json()["short_id"]

    second = load_service("shorturl_app", "shorturl_main_b", str(tmp_path))
    with TestClient(second.app, follow_redirects=False) as client:
        r = client.get(f"/{short_id}")
    assert r.status_code == 307
    assert r.headers["location"] == "https://example.com/d"
