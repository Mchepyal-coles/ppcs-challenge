"""PPCS-004: reject invalid promo prices with a clear 400 client error.

The contract (api-contract.md) reserves 400 for invalid price relationships:
was_price <= 0, now_price < 0, now_price > was_price. Valid promos keep the
existing verdict shape.
"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _post(sku, was, now):
    return client.post(
        "/validate", json={"sku": sku, "was_price": was, "now_price": now}
    )


def test_was_price_zero_is_rejected():
    r = _post("SKU-1", 0.0, 0.0)
    assert r.status_code == 400
    assert r.json()["detail"]["reason_code"] == "was_price_not_positive"


def test_was_price_negative_is_rejected():
    r = _post("SKU-1", -5.0, 1.0)
    assert r.status_code == 400
    assert r.json()["detail"]["reason_code"] == "was_price_not_positive"


def test_now_price_negative_is_rejected():
    r = _post("SKU-1", 10.0, -1.0)
    assert r.status_code == 400
    assert r.json()["detail"]["reason_code"] == "now_price_negative"


def test_now_price_greater_than_was_price_is_rejected():
    r = _post("SKU-1", 10.0, 11.0)
    assert r.status_code == 400
    assert r.json()["detail"]["reason_code"] == "now_exceeds_was"


def test_valid_promo_still_returns_verdict_shape():
    r = _post("SKU-OK", 10.0, 9.0)
    assert r.status_code == 200
    assert r.json() == {
        "sku": "SKU-OK",
        "discount_pct": 10,
        "was_now_compliant": True,
    }


def test_now_equal_to_was_is_allowed_zero_discount():
    # now == was is a valid (0%) promo, not an error; it is simply non-compliant.
    r = _post("SKU-1", 10.0, 10.0)
    assert r.status_code == 200
    assert r.json()["was_now_compliant"] is False
