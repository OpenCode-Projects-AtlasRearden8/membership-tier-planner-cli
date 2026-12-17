"""Core modeling of membership tiers: prices, benefits, fees, churn, net income."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class PlatformFee:
    """Platform fee applied to gross revenue from a single subscriber."""
    name: str          # "patreon" or "substack"
    rate: float        # percentage of gross (e.g. 0.08 = 8%)
    processing_rate: float = 0.029   # ~2.9% payment processing per transaction
    fixed_processing_per_subscriber: float = 0.30  # $0.30 flat per subscriber per period


@dataclass
class Tier:
    """A single membership tier for a creator's Patreon/Substack offering."""
    name: str
    price_monthly: float      # dollars charged per subscriber per month
    subscribers: int          # expected number of paying subscribers
    platform: str             # "patreon" or "substack"
    plan: str = ""            # "pro" / "premium" for patreon only; ignored otherwise
    benefits: List[str] = field(default_factory=list)
    cost_per_subscriber_monthly: float = 0.0   # cost to deliver benefits per subscriber/month
    churn_rate_monthly: float = 0.0              # fraction of subscribers lost each month (0..1)


def _patreon_rate(plan: str) -> float:
    rates = {"pro": 0.08, "premium": 0.12}
    return rates.get(plan, 0.08)


def compute_net(tier: Tier) -> dict:
    """Return the financial breakdown for one snapshot of a tier."""
    plat = tier.platform.lower()
    if plat == "patreon":
        rate = _patreon_rate(tier.plan) if tier.plan else 0.08
    elif plat == "substack":
        rate = 0.10
    else:
        raise ValueError(f"Unknown platform {plat!r} for tier {tier.name!r}")

    gross = tier.price_monthly * tier.subscribers
    platform_fee = gross * rate
    processing_fee = gross * 0.029 + tier.subscribers * 0.30
    delivery_cost = tier.cost_per_subscriber_monthly * tier.subscribers
    net = gross - platform_fee - processing_fee - delivery_cost

    return {
        "name": tier.name,
        "platform": tier.platform,
        "rate": rate,
        "gross": gross,
        "platform_fee": platform_fee,
        "processing_fee": processing_fee,
        "delivery_cost": delivery_cost,
        "net": net,
    }


def project_tier(tier: Tier, months: int = 12) -> list[dict]:
    """Month-by-month projection of net income for a tier over `months`."""
    history = []
    subs = tier.subscribers
    for m in range(1, months + 1):
        net_snapshot = compute_net(tier)
        net = net_snapshot["net"]
        # apply churn to this month's subscriber base
        remaining = max(0, subs * (1 - tier.churn_rate_monthly))  # approximate end-of-month
        history.append({
            "month": m,
            "starting_subscribers": subs,
            "ending_subscribers": round(remaining),
            "gross": net_snapshot["gross"],
            "platform_fee": net_snapshot["platform_fee"],
            "processing_fee": net_snapshot["processing_fee"],
            "delivery_cost": net_snapshot["delivery_cost"],
            "net": net,
        })
        subs = remaining
    return history


def flag_lossing(tier: Tier, months: int = 12) -> bool:
    """True if any projected month shows negative net income."""
    proj = project_tier(tier, months)
    return any(h["net"] < 0 for h in proj)
