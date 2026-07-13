import pytest

from app.main import PromoIn, validate


def test_validate_returns_existing_verdict_shape():
    response = validate(PromoIn(sku="SKU-OK", was_price=10.00, now_price=9.00))

    assert response == {
        "sku": "SKU-OK",
        "discount_pct": 10,
        "was_now_compliant": True,
    }


def test_validate_rejects_marginal_discount_below_threshold():
    # 4.6% markdown must be reported non-compliant (PPCS-001 fixed): the true
    # discount is no longer rounded up to 5% before the threshold check.
    response = validate(PromoIn(sku="SKU-1", was_price=10.00, now_price=9.54))

    assert response["sku"] == "SKU-1"
    assert response["was_now_compliant"] is False
    assert response["discount_pct"] == pytest.approx(4.6)
