# ShopMind AI — Test Suite (Step 2)

**Blueprint:** `resources/blueprint.md` v1.1  
**Runner:** `pytest -q` (from `backend/`)  
**Policy:** Mock external HTTP (LLM, webhook) only; domain layer uses real objects where possible.

## Setup (Python 3.12.3)

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python --version   # expect Python 3.12.3
pip install -e ".[dev]"
pytest -q
```

Or use the helper script (handles missing `ensurepip` on some Ubuntu installs):

```bash
cd backend
bash scripts/setup.sh
source .venv/bin/activate
pytest -q
```

If `python3.12 -m venv` fails with `ensurepip is not available`:

```bash
sudo apt install python3.12-venv
```

Expected state after M1–M22: **77 tests pass** (`pytest -q`) — mocks for LLM/webhook; `MemoryStore` for DB in tests.

## Coverage matrix

| Contract / Failure ID | Test function(s) | File | Status |
|----------------------|------------------|------|--------|
| API-01 | `test_API_01__returns_active_products` | integration/test_routes_orders.py | GREEN |
| API-01 | `test_API_01__list_active_products_only` | unit/test_product_service.py | GREEN |
| API-02 | `test_API_02__creates_conversation_with_greeting` | integration/test_routes_orders.py | GREEN |
| API-02 | `test_API_02__start_conversation_returns_greeting` | unit/test_order_bot_service.py | GREEN |
| API-02 | `test_API_02__greeting_without_customer_name` | unit/test_order_bot_service.py | GREEN |
| API-02 | `test_API_02__catalog_snapshot_immutable_copy` | unit/test_product_service.py | GREEN |
| API-03 | `test_API_03__send_message_returns_assistant` | integration/test_routes_orders.py | GREEN |
| API-03 | `test_API_03__process_message_returns_assistant` | unit/test_order_bot_service.py | GREEN |
| API-04 | `test_API_04__extract_returns_order` | integration/test_routes_orders.py | GREEN |
| API-04 | `test_API_04__extract_returns_order_payload` | unit/test_order_extract_service.py | GREEN |
| API-04 | `test_API_04_schema__valid_order_payload_parses` | unit/test_schemas.py | GREEN |
| API-05 | `test_API_05__get_order_by_id` | integration/test_routes_admin.py | GREEN |
| API-06 | `test_API_06__summarize_reviews` | integration/test_routes_reviews_content.py | GREEN |
| API-06 | `test_API_06__summarize_returns_structured_summary` | unit/test_review_services.py | GREEN |
| API-06 | `test_API_06_schema__analyze_request_valid` | unit/test_schemas.py | GREEN |
| API-07 | `test_API_07__analyze_reviews` | integration/test_routes_reviews_content.py | GREEN |
| API-07 | `test_API_07__analyze_returns_per_review_results` | unit/test_review_services.py | GREEN |
| API-07 | `test_API_07_schema__would_recommend_null_allowed` | unit/test_schemas.py | GREEN |
| API-08 | `test_API_08__transform_content` | integration/test_routes_reviews_content.py | GREEN |
| API-08 | `test_API_08__transform_tone_returns_output` | unit/test_content_services.py | GREEN |
| API-08 | `test_API_08_schema__seo_description_target_optional` | unit/test_schemas.py | GREEN |
| API-09 | `test_API_09__expand_promo_email` | integration/test_routes_reviews_content.py | GREEN |
| API-09 | `test_API_09__expand_promo_email_returns_subject_and_body` | unit/test_content_services.py | GREEN |
| API-09 | `test_API_09_schema__expand_request_accepts_bullets` | unit/test_schemas.py | GREEN |
| API-10 | `test_API_10__create_product` | integration/test_routes_admin.py | GREEN |
| API-11 | `test_API_11__get_prompt_template` | integration/test_routes_admin.py | GREEN |
| API-11 | `test_API_11__update_prompt_increments_version` | integration/test_routes_admin.py | GREEN |
| API-11 | `test_API_11__get_template_by_slug` | unit/test_prompt_service.py | GREEN |
| API-11 | `test_API_11__update_increments_version` | unit/test_prompt_service.py | GREEN |
| API-12 | `test_API_12__list_llm_logs` | integration/test_routes_admin.py | GREEN |
| API-13 | `test_API_13__dashboard_aggregates` | integration/test_routes_admin.py | GREEN |
| API-14 | `test_API_14__close_conversation` | integration/test_routes_admin.py | GREEN |
| SVC-01 | `test_SVC_01__chat_completion_returns_content_and_tokens` | unit/test_llm_client.py | GREEN |
| SVC-02 | `test_SVC_02__dispatch_sends_hmac_header` | unit/test_webhook_service.py | GREEN |
| SVC-03 | `test_SVC_03__valid_payload_passes` | unit/test_order_validator.py | GREEN |
| F-01 | `test_F_01__empty_reviews_returns_422` | integration/test_routes_reviews_content.py | GREEN |
| F-01 | `test_F_01__empty_reviews_rejected` | unit/test_review_services.py | GREEN |
| F-01 | `test_F_01_schema__empty_reviews_rejected` | unit/test_schemas.py | GREEN |
| F-02 | `test_F_02__fifty_one_reviews_returns_422` | integration/test_routes_reviews_content.py | GREEN |
| F-02 | `test_F_02__fifty_one_reviews_rejected` | unit/test_review_services.py | GREEN |
| F-02 | `test_F_02_schema__fifty_one_reviews_rejected` | unit/test_schemas.py | GREEN |
| F-03 | `test_F_03__message_on_closed_conversation_returns_409` | integration/test_routes_orders.py | GREEN |
| F-03 | `test_F_03__message_on_extracted_conversation_rejected` | unit/test_order_bot_service.py | GREEN |
| F-04 | `test_F_04__duplicate_extract_returns_409_with_order_id` | integration/test_routes_orders.py | GREEN |
| F-04 | `test_F_04__duplicate_extract_returns_existing_order_id` | unit/test_order_extract_service.py | GREEN |
| F-04 | `test_F_04_models__order_conversation_unique_constraint` | unit/test_models.py | GREEN |
| F-05 | `test_F_05__message_after_extract_returns_409` | integration/test_routes_orders.py | GREEN |
| F-06 | `test_F_06__llm_retries_twice_on_503` | unit/test_llm_client.py | GREEN |
| F-06 | `test_F_06_exception__llm_unavailable_maps_503` | unit/test_exceptions.py | GREEN |
| F-07 | `test_F_07__llm_logs_without_auth_returns_401` | integration/test_routes_admin.py | GREEN |
| F-07 | `test_F_07__summarize_without_auth_returns_401` | integration/test_routes_reviews_content.py | GREEN |
| F-07 | `test_F_07_auth__missing_token_raises_unauthorized` | unit/test_auth.py | GREEN |
| F-08 | `test_F_08_validator__price_mismatch_raises` | unit/test_order_validator.py | GREEN |
| F-08 | `test_F_08_exception__catalog_validation_maps_422` | unit/test_exceptions.py | GREEN |
| F-09 | `test_F_09__empty_catalog_blocks_conversation` | integration/test_routes_orders.py | GREEN |
| F-09 | `test_F_09__empty_catalog_rejects_start` | unit/test_order_bot_service.py | GREEN |
| F-10 | `test_F_10_webhook__oms_500_marks_failed` | unit/test_webhook_service.py | GREEN |
| F-11 | `test_F_11_webhook__empty_url_skipped` | unit/test_webhook_service.py | GREEN |
| F-12 | `test_F_12__analyze_parse_failure_returns_502` | integration/test_routes_reviews_content.py | GREEN |
| F-12 | `test_F_12__analyze_count_mismatch_rejected` | unit/test_review_services.py | GREEN |
| F-13 | `test_F_13__injection_message_stored_verbatim` | unit/test_order_bot_service.py | GREEN |
| F-14 | `test_F_14__concurrent_extract_single_order` | unit/test_order_extract_service.py | GREEN |
| F-15 | `test_F_15__transform_missing_target_returns_422` | integration/test_routes_reviews_content.py | GREEN |
| F-15 | `test_F_15__transform_tone_missing_target` | unit/test_content_services.py | GREEN |
| F-15 | `test_F_15_schema__transform_tone_requires_target` | unit/test_schemas.py | GREEN |
| F-16 | `test_F_16_validator__unknown_sku_raises` | unit/test_order_validator.py | GREEN |
| F-17 | `test_F_17_validator__subtotal_mismatch_raises` | unit/test_order_validator.py | GREEN |
| F-17 | `test_F_17_schema__subtotal_mismatch_rejected` | unit/test_schemas.py | GREEN |
| F-18 | `test_F_18__shopper_routes_public_no_auth_required` | integration/test_routes_admin.py | GREEN |
| M2 | `test_M2_exception_to_http__returns_envelope` | unit/test_exceptions.py | GREEN |
| M3 | `test_M3_models__table_names_defined` | unit/test_models.py | GREEN |
| M4 | `test_M4__session_yields_and_closes` | integration/test_db_session.py | GREEN |
| M19 | `test_M19__health_endpoint_exists` | integration/test_app.py | GREEN |
| M19 | `test_M19__error_envelope_shape_on_failure` | integration/test_app.py | GREEN |

All contract, failure, and milestone behavioral tests are **GREEN** as of M22 completion.

## Milestone mapping

| Milestone | Primary test file(s) |
|-----------|---------------------|
| M1 | unit/test_schemas.py |
| M2 | unit/test_exceptions.py |
| M3 | unit/test_models.py |
| M4 | integration/test_db_session.py |
| M6 | unit/test_llm_client.py |
| M7 | unit/test_prompt_service.py |
| M8–M9 | unit/test_product_service.py |
| M10 | unit/test_order_validator.py |
| M11 | unit/test_webhook_service.py |
| M12 | unit/test_order_bot_service.py |
| M13 | unit/test_order_extract_service.py |
| M14–M15 | unit/test_review_services.py |
| M16–M17 | unit/test_content_services.py |
| M18 | unit/test_auth.py |
| M19 | integration/test_app.py |
| M20 | integration/test_routes_orders.py |
| M21 | integration/test_routes_reviews_content.py |
| M22 | integration/test_routes_admin.py |
