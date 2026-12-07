#!/usr/bin/env bash
# Smoke-тест уже запущенных контейнеров (проверка по HTTP, как в задании).
#
# Использование:
#   ./scripts/smoke_test.sh [TODO_URL] [SHORTURL_URL]
# По умолчанию: http://localhost:8000 и http://localhost:8001 (порты из README).
#
# Скрипт создаёт тестовые записи, поэтому запускайте его на стенде,
# где лишние задачи и ссылки не мешают.

set -u

TODO_URL="${1:-http://localhost:8000}"
SHORT_URL="${2:-http://localhost:8001}"

PASS=0
FAIL=0

# check <описание> <ожидаемый_код> <метод> <url> [тело_json]
# Сохраняет тело ответа в глобальную переменную BODY.
check() {
    local name="$1" expected="$2" method="$3" url="$4" data="${5:-}"
    local tmp code
    tmp="$(mktemp)"
    if [ -n "$data" ]; then
        code=$(curl -s -o "$tmp" -w '%{http_code}' -X "$method" "$url" \
            -H 'Content-Type: application/json' -d "$data")
    else
        code=$(curl -s -o "$tmp" -w '%{http_code}' -X "$method" "$url")
    fi
    BODY="$(cat "$tmp")"
    rm -f "$tmp"
    if [ "$code" = "$expected" ]; then
        echo "  OK    $name ($code)"
        PASS=$((PASS + 1))
    else
        echo "  FAIL  $name: ожидали $expected, получили $code. Ответ: $BODY"
        FAIL=$((FAIL + 1))
    fi
}

# json_field <поле> — достаёт значение поля из BODY (нужен python3, есть в macOS/Linux)
json_field() {
    printf '%s' "$BODY" | python3 -c 'import sys, json; print(json.load(sys.stdin)[sys.argv[1]])' "$1"
}

echo "ToDo-сервис: $TODO_URL"
check "документация /docs" 200 GET "$TODO_URL/docs"
check "создание задачи" 201 POST "$TODO_URL/items" '{"title":"smoke: задача","description":"проверка"}'
ITEM_ID="$(json_field id)"
check "получение списка" 200 GET "$TODO_URL/items"
check "получение задачи по ID" 200 GET "$TODO_URL/items/$ITEM_ID"
check "обновление задачи" 200 PUT "$TODO_URL/items/$ITEM_ID" '{"completed":true}'
check "обновление с null в title отклоняется" 422 PUT "$TODO_URL/items/$ITEM_ID" '{"title":null}'
check "удаление задачи" 200 DELETE "$TODO_URL/items/$ITEM_ID"
check "удалённая задача не найдена" 404 GET "$TODO_URL/items/$ITEM_ID"

echo
echo "Сервис сокращения URL: $SHORT_URL"
check "документация /docs" 200 GET "$SHORT_URL/docs"
check "создание короткой ссылки" 201 POST "$SHORT_URL/shorten" '{"url":"https://example.com/smoke"}'
SHORT_ID="$(json_field short_id)"
check "редирект на полный URL (307)" 307 GET "$SHORT_URL/$SHORT_ID"
check "статистика по ссылке" 200 GET "$SHORT_URL/stats/$SHORT_ID"
if [ "$(json_field clicks)" = "1" ]; then
    echo "  OK    счётчик переходов = 1"
    PASS=$((PASS + 1))
else
    echo "  FAIL  счётчик переходов: ожидали 1, получили $(json_field clicks)"
    FAIL=$((FAIL + 1))
fi
check "неизвестный short_id → 404" 404 GET "$SHORT_URL/stats/AAAAAAAA"

echo
echo "Итого: пройдено $PASS, не пройдено $FAIL"
[ "$FAIL" -eq 0 ]
