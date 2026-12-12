# Результаты тестирования

- Дата запуска: 2026-12-11
- Команда: `.venv/bin/python -m pytest tests -v`
- Окружение: macOS, Python 3.15.2, pytest 9.2.0
- Итог: **37 passed, 0 failed** (0.50 с)

## Тесты сервиса сокращения URL (`tests/test_shorturl.py`) — 13 passed

| Тест | Результат |
|---|---|
| test_swagger_docs_available | PASSED |
| test_shorten_returns_id_short_url_and_original | PASSED |
| test_short_ids_are_unique | PASSED |
| test_shorten_rejects_invalid_url[plain-text] | PASSED |
| test_shorten_rejects_invalid_url[javascript-scheme] | PASSED |
| test_shorten_rejects_invalid_url[malformed] | PASSED |
| test_shorten_requires_url_field | PASSED |
| test_redirect_is_307_to_original_url | PASSED |
| test_redirect_unknown_id_returns_404 | PASSED |
| test_stats_contains_expected_fields | PASSED |
| test_clicks_increase_on_each_redirect | PASSED |
| test_stats_unknown_id_returns_404 | PASSED |
| test_links_survive_app_restart | PASSED |

## Тесты ToDo-сервиса (`tests/test_todo.py`) — 24 passed

| Тест | Результат |
|---|---|
| test_swagger_docs_available | PASSED |
| test_create_sets_defaults | PASSED |
| test_create_keeps_given_fields | PASSED |
| test_ids_are_not_reused_after_delete | PASSED |
| test_list_is_empty_on_fresh_db | PASSED |
| test_list_returns_items_in_id_order | PASSED |
| test_get_existing_item | PASSED |
| test_get_missing_item_returns_404 | PASSED |
| test_update_changes_only_given_fields | PASSED |
| test_update_description_to_null_is_allowed | PASSED |
| test_update_with_empty_body_keeps_item | PASSED |
| test_update_missing_item_returns_404 | PASSED |
| test_delete_existing_item | PASSED |
| test_delete_missing_item_returns_404 | PASSED |
| test_create_rejects_invalid_payload[empty-title] | PASSED |
| test_create_rejects_invalid_payload[too-long-title] | PASSED |
| test_create_rejects_invalid_payload[null-title] | PASSED |
| test_create_rejects_invalid_payload[bad-completed] | PASSED |
| test_update_rejects_invalid_payload[null-title] | PASSED |
| test_update_rejects_invalid_payload[null-completed] | PASSED |
| test_update_rejects_invalid_payload[empty-title] | PASSED |
| test_update_rejects_invalid_payload[too-long-title] | PASSED |
| test_non_integer_id_is_rejected | PASSED |
| test_data_survives_app_restart | PASSED |

## Примечания

- Тесты используют временную базу SQLite (`tmp_path`), рабочие тома и данные не затрагиваются.
- Для запуска создано виртуальное окружение `.venv` и установлены зависимости из `todo_app/requirements.txt` и `requirements-dev.txt`.
