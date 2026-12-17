"""Format tier projections as Markdown or JSON."""

import json
from typing import List

from .model import Tier, compute_net, project_tier, flag_lossing


def _fmt_money(x: float) -> str:
    return f"${x:,.2f}"


def format_markdown(tiers: List[Tier], months: int = 12) -> str:
    """Return a Markdown report for all tiers."""
    lines = [
        "# Membership Tier Projection",
        "",
        f"Projection period: {months} months",
        "",
        "## Summary",
        "",
        "| Tier | Platform | Price | Subscribers | Monthly Net | Status |",
        "|------|----------|-------|-------------|-------------|--------|",
    ]
    for t in tiers:
        snap = compute_net(t)
        net = snap["net"]
        status = "⚠️ LOSS-MAKING" if flag_lossing(t, months) else "✅ Viable"
        lines.append(f"| {t.name} | {t.platform} | ${t.price_monthly:,.2f} | {t.subscribers} | {_fmt_money(net)} | {status} |")

    lines.append("")
    lines.append("## Detailed Projections")
    lines.append("")

    for t in tiers:
        proj = project_tier(t, months)
        lines.append(f"### {t.name} ({t.platform}{f' {t.plan}' if t.plan else ''})")
        lines.append("")
        lines.append(
            "| Month | Start Subs | End Subs | Gross | Platform Fee | Proc. Fee | Delivery Cost | Net |"
        )
        lines.append(
            "|-------|------------|----------|-------|--------------|-----------|---------------|-----|"
        )
        for h in proj:
            lines.append(
                f"| {h['month']} | {h['starting_subscribers']} | {h['ending_subscribers']} | "
                f"{_fmt_money(h['gross'])} | {_fmt_money(h['platform_fee'])} | "
                f"{_fmt_money(h['processing_fee'])} | {_fmt_money(h['delivery_cost'])} | "
                f"{_fmt_money(h['net'])} |"
            )
        lines.append("")

    lines.append("---\n")
    lines.append("*Not financial advice. Projections are estimates based on assumed churn and fixed fees. "
                 "Actual platform fees may vary. Consult a qualified professional before making business decisions.*")
    return "\n".join(lines)


def format_json(tiers: List[Tier], months: int = 12) -> str:
    """Return a JSON report for all tiers."""
    data = []
    for t in tiers:
        snap = compute_net(t)
        proj = project_tier(t, months)
        data.append({
            "name": t.name,
            "platform": t.platform,
            "plan": t.plan,
            "price_monthly": t.price_monthly,
            "subscribers": t.subscribers,
            "churn_rate_monthly": t.churn_rate_monthly,
            "cost_per_subscriber_monthly": t.cost_per_subscriber_monthly,
            "benefits": t.benefits,
            "monthly_snapshot": snap,
            "projection_months": months,
            "projection": proj,
            "loss_making": flag_lossing(t, months),
        })
    return json.dumps(data, indent=2)
