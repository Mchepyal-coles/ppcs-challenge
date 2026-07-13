"""Promotional pricing compliance rules.

Deliberately small and a little flawed — this is the surface the challenge
backlog acts on. PPCS-001 lives in `discount_pct` below.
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


def _raw_discount_pct(promo: Promo) -> float:
    """Unrounded percentage markdown from was→now — the true compliance value."""
    return (promo.was_price - promo.now_price) / promo.was_price * 100


def discount_pct(promo: Promo) -> int:
    """Rounded whole-percent markdown, for display only.

    Per api-contract.md this is the rounded display value; it must NOT be used
    as the threshold gate (that is what PPCS-001 got wrong). Compliance decisions
    use the unrounded markdown via `is_was_now_compliant`.
    """
    return round(_raw_discount_pct(promo))


def is_was_now_compliant(promo: Promo) -> bool:
    """A was/now promo is compliant only if the *unrounded* markdown clears
    MIN_DISCOUNT_PCT — so a marginal 4.6% discount does not round up past the bar.
    """
    return _raw_discount_pct(promo) >= MIN_DISCOUNT_PCT


#: Stable machine-readable rule identifier for the was/now discount rule.
RULE_WAS_NOW = "was_now"


def rule_failures(promo: Promo) -> list[dict[str, str]]:
    """PPCS-024: structured, machine-readable reasons for each failed rule.

    Returns one {"rule_id", "reason_code"} entry per failing rule; an empty list
    when the promo passes every rule. Reason codes are stable identifiers, not
    prose — callers key on them, so keep them boring and unchanged over time.
    """
    failures: list[dict[str, str]] = []
    if not is_was_now_compliant(promo):
        failures.append(
            {"rule_id": RULE_WAS_NOW, "reason_code": "discount_below_threshold"}
        )
    return failures
