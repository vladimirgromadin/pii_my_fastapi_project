"""Тесты сервиса сокращения URL: документация, создание, редирект, статистика, сохранность данных."""
import pytest

URL = "https://example.com/a"
UNKNOWN_ID = "AAAAAAAA"


def shorten(client, url=URL):
    """Создаёт короткую ссылку и возвращает JSON-ответ."""
    response = client.post("/shorten", json={"url": url})
    assert response.status_code == 201, response.text
    return response.json()


# --- документация ---------------------------------------------------------


def test_swagger_docs_available(shorturl):
    assert shorturl.get("/docs").status_code == 200


# --- создание -------------------------------------------------------------


def test_shorten_returns_id_short_url_and_original(shorturl):
    body = shorten(shorturl)
    assert len(body["short_id"]) == 8
    assert body["short_url"].endswith("/" + body["short_id"])
    assert body["url"] == URL


def test_short_ids_are_unique(shorturl):
    ids = {shorten(shorturl, f"https://example.com/{n}")["short_id"] for n in range(20)}
    assert len(ids) == 20


@pytest.mark.parametrize(
    "url",
    ["not a url", "javascript:alert(1)", "ftp//broken"],
    ids=["plain-text", "javascript-scheme", "malformed"],
)
def test_shorten_rejects_invalid_url(shorturl, url):
    assert shorturl.post("/shorten", json={"url": url}).status_code == 422


def test_shorten_requires_url_field(shorturl):
    assert shorturl.post("/shorten", json={}).status_code == 422


# --- редирект --------------------------------------------------------------


def test_redirect_is_307_to_original_url(shorturl):
    short_id = shorten(shorturl)["short_id"]
    response = shorturl.get(f"/{short_id}")
    assert response.status_code == 307
    assert response.headers["location"] == URL


def test_redirect_unknown_id_returns_404(shorturl):
    assert shorturl.get(f"/{UNKNOWN_ID}").status_code == 404


# --- статистика ------------------------------------------------------------


def test_stats_contains_expected_fields(shorturl):
    short_id = shorten(shorturl)["short_id"]
    body = shorturl.get(f"/stats/{short_id}").json()
    assert set(body) == {"short_id", "url", "clicks", "created_at"}
    assert body["short_id"] == short_id
    assert body["url"] == URL
    assert body["clicks"] == 0


def test_clicks_increase_on_each_redirect(shorturl):
    short_id = shorten(shorturl)["short_id"]
    for _ in range(3):
        shorturl.get(f"/{short_id}")
    assert shorturl.get(f"/stats/{short_id}").json()["clicks"] == 3


def test_stats_unknown_id_returns_404(shorturl):
    assert shorturl.get(f"/stats/{UNKNOWN_ID}").status_code == 404


# --- сохранность данных ---------------------------------------------------


def test_links_survive_app_restart(load_service):
    _, first = load_service("shorturl_app", follow_redirects=False)
    with first:
        short_id = shorten(first)["short_id"]

    _, second = load_service("shorturl_app", follow_redirects=False)
    with second:
        response = second.get(f"/{short_id}")
    assert response.status_code == 307
    assert response.headers["location"] == URL
