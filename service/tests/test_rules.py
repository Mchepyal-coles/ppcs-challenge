from datetime import date

from app.rules import (
    MIN_DAYS,
    Promo,
    is_duration_compliant,
    is_was_now_compliant,
    promo_duration_days,
)


def test_genuine_discount_passes():
    # 10% markdown — clearly compliant.
    assert is_was_now_compliant(Promo("A", was_price=10.00, now_price=9.00)) is True


def test_deep_discount_passes():
    assert is_was_now_compliant(Promo("C", was_price=20.00, now_price=15.00)) is True


def test_marginal_discount_below_threshold_fails():
    # 4.6% markdown must FAIL the 5% genuine-discount bar.
    # Currently rounds up to 5% and wrongly passes — this is PPCS-001.
    assert is_was_now_compliant(Promo("B", was_price=10.00, now_price=9.54)) is False


# --- PPCS-006: minimum promotion duration rule -----------------------------
#
# Duration is counted *inclusively* per the API contract: a promo running from
# start_date through end_date spans (end - start).days + 1 calendar days. It
# must span at least MIN_DAYS (7) to pass the duration rule.


def test_duration_days_counts_endpoints_inclusively():
    # Mon 13th through Sun 19th is a 7-calendar-day span.
    days = promo_duration_days(date(2026, 7, 13), date(2026, 7, 19))
    assert days == 7


def test_seven_day_promotion_is_duration_compliant():
    # 7 calendar days (inclusive) meets the minimum.
    assert is_duration_compliant(date(2026, 7, 13), date(2026, 7, 19)) is True


def test_six_day_promotion_is_not_duration_compliant():
    # 6 calendar days (inclusive) is one day short of the minimum.
    assert is_duration_compliant(date(2026, 7, 13), date(2026, 7, 18)) is False


def test_single_day_promotion_is_not_duration_compliant():
    assert is_duration_compliant(date(2026, 7, 13), date(2026, 7, 13)) is False


def test_end_before_start_is_not_duration_compliant():
    assert is_duration_compliant(date(2026, 7, 20), date(2026, 7, 13)) is False


def test_min_days_threshold_is_seven():
    assert MIN_DAYS == 7
