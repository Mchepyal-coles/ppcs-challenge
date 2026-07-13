"""Promotional pricing compliance rules.

Deliberately small and a little flawed — this is the surface the challenge
backlog acts on. PPCS-001 lives in `discount_pct` below.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

#: A markdown must be at least this deep to count as a genuine discount.
MIN_DISCOUNT_PCT = 5.0

#: A promotion must run for at least this many calendar days (PPCS-006).
MIN_DAYS = 7


@dataclass
class Promo:
    sku: str
    was_price: float
    now_price: float


def discount_pct(promo: Promo) -> float:
    """Percentage markdown from was→now.

    BUG (PPCS-001): rounds to a whole percent *before* the threshold check, so a
    4.6% discount becomes 5% and wrongly clears the genuine-discount bar.
    """
    return round((promo.was_price - promo.now_price) / promo.was_price * 100)


def is_was_now_compliant(promo: Promo) -> bool:
    """A was/now promo is compliant only if the markdown clears MIN_DISCOUNT_PCT."""
    return discount_pct(promo) >= MIN_DISCOUNT_PCT


def promo_duration_days(start_date: date, end_date: date) -> int:
    """Length of a promotion in calendar days, counted *inclusively*.

    Both endpoints count, so a promo from the 13th through the 19th spans 7
    days. The API contract pins this inclusive convention (PPCS-006); an
    exclusive count would be off by one and silently fail the 7-day boundary.
    """
    return (end_date - start_date).days + 1


def is_duration_compliant(start_date: date, end_date: date) -> bool:
    """A promo is duration-compliant only if it spans at least MIN_DAYS calendar
    days (inclusive). An end date before the start date is never compliant."""
    return promo_duration_days(start_date, end_date) >= MIN_DAYS
