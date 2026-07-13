"""Promotional pricing compliance rules.

Deliberately small — this is the surface the challenge backlog acts on.
"""
from __future__ import annotations

from dataclasses import dataclass

#: A markdown must be at least this deep to count as a genuine discount.
MIN_DISCOUNT_PCT = 5.0


@dataclass
class Promo:
    sku: str
    was_price: float
    now_price: float


def discount_pct(promo: Promo) -> float:
    """Exact percentage markdown from was→now.

    The threshold check must run against the true markdown — rounding here would
    let a marginal 4.6% discount clear the 5% genuine-discount bar (PPCS-001).
    """
    return (promo.was_price - promo.now_price) / promo.was_price * 100


def is_was_now_compliant(promo: Promo) -> bool:
    """A was/now promo is compliant only if the markdown clears MIN_DISCOUNT_PCT."""
    return discount_pct(promo) >= MIN_DISCOUNT_PCT
