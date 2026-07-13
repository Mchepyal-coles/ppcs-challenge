"""PPCS-024: structured rule failure reasons on the /validate response.

Per api-contract.md, a `failures` array is present ONLY when at least one rule
fails; each entry carries a stable machine-readable rule_id and reason_code.
Passing promos omit `failures` entirely, and was_now_compliant is unchanged.
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _post(sku, was, now):
    return client.post(
        "/validate", json={"sku": sku, "was_price": was, "now_price": now}
    ).json()


def test_passing_promo_has_no_failures_key():
    body = _post("SKU-OK", 10.0, 9.0)
    assert body["was_now_compliant"] is True
    assert "failures" not in body


def test_failing_promo_returns_structured_reason():
    body = _post("SKU-1", 10.0, 9.54)  # 4.6% — below threshold
    assert body["was_now_compliant"] is False
    assert body["failures"] == [
        {"rule_id": "was_now", "reason_code": "discount_below_threshold"}
    ]


def test_reason_codes_are_stable_strings():
    body = _post("SKU-1", 10.0, 9.54)
    reason = body["failures"][0]
    assert isinstance(reason["rule_id"], str) and reason["rule_id"]
    assert isinstance(reason["reason_code"], str) and reason["reason_code"]


def test_existing_verdict_fields_unchanged_for_passing_promo():
    # was_now_compliant / discount_pct / sku must not change shape (contract).
    body = _post("SKU-OK", 10.0, 9.0)
    assert body["sku"] == "SKU-OK"
    assert body["discount_pct"] == 10
    assert body["was_now_compliant"] is True
