from app.main import PromoIn, validate


def test_validate_returns_existing_verdict_shape():
    # No dates supplied: the duration rule is not evaluated, so the response
    # shape is unchanged from the stable contract.
    response = validate(PromoIn(sku="SKU-OK", was_price=10.00, now_price=9.00))

    assert response == {
        "sku": "SKU-OK",
        "discount_pct": 10,
        "was_now_compliant": True,
    }


def test_validate_exposes_seeded_ppcs_001_bug_for_dry_run():
    response = validate(PromoIn(sku="SKU-1", was_price=10.00, now_price=9.54))

    assert response == {
        "sku": "SKU-1",
        "discount_pct": 5,
        "was_now_compliant": True,
    }


# --- PPCS-006: minimum promotion duration rule -----------------------------


def test_validate_omits_duration_when_dates_absent():
    # duration_compliant must be absent (not None) when no dates are supplied,
    # so the stable contract shape is preserved for date-less callers.
    response = validate(PromoIn(sku="SKU-OK", was_price=10.00, now_price=9.00))

    assert "duration_compliant" not in response


def test_validate_seven_day_promo_is_duration_compliant():
    response = validate(
        PromoIn(
            sku="SKU-7D",
            was_price=10.00,
            now_price=9.00,
            start_date="2026-07-13",
            end_date="2026-07-19",
        )
    )

    assert response == {
        "sku": "SKU-7D",
        "discount_pct": 10,
        "was_now_compliant": True,
        "duration_compliant": True,
    }


def test_validate_six_day_promo_is_not_duration_compliant():
    # Was/Now passes, duration fails — the two rules are independent.
    response = validate(
        PromoIn(
            sku="SKU-6D",
            was_price=10.00,
            now_price=9.00,
            start_date="2026-07-13",
            end_date="2026-07-18",
        )
    )

    assert response == {
        "sku": "SKU-6D",
        "discount_pct": 10,
        "was_now_compliant": True,
        "duration_compliant": False,
    }


def test_validate_combined_failure_reports_both_rules_independently():
    # 4.0% markdown (fails was/now even under the seeded rounding) AND a 6-day
    # window (fails duration). Both rule results are reported independently.
    response = validate(
        PromoIn(
            sku="SKU-BAD",
            was_price=10.00,
            now_price=9.60,
            start_date="2026-07-13",
            end_date="2026-07-18",
        )
    )

    assert response == {
        "sku": "SKU-BAD",
        "discount_pct": 4,
        "was_now_compliant": False,
        "duration_compliant": False,
    }
