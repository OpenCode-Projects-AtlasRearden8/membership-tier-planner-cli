"""Tests for the membership-tier planner model."""

import json
import pytest

from tier_planner.model import Tier, PlatformFee, compute_net, project_tier, flag_lossing


def test_compute_net_basic():
    tier = Tier(
        name="Founding Member",
        price_monthly=5.00,
        subscribers=20,
        platform="substack",
    )
    snap = compute_net(tier)
    assert snap["gross"] == 100.00
    assert snap["net"] < 100.00  # fees eat some


def test_compute_net_patreon_pro():
    tier = Tier(
        name="Patron",
        price_monthly=5.00,
        subscribers=100,
        platform="patreon",
        plan="pro",
    )
    snap = compute_net(tier)
    assert snap["platform_fee"] > 0
    # Patreon Pro 8% + 2.9% + $0.30 per subscriber ~ 8% + 2.9% + $30
    expected_net = 500 - 40 - (500 * 0.029 + 100 * 0.30)
    assert snap["net"] == expected_net


def test_flag_lossing_positive():
    tier = Tier(
        name="Viable Tier",
        price_monthly=10.00,
        subscribers=100,
        platform="substack",
        cost_per_subscriber_monthly=1.00,
    )
    assert not flag_lossing(tier)


def test_flag_lossing_negative():
    tier = Tier(
        name="Loss Tier",
        price_monthly=5.00,
        subscribers=20,
        platform="substack",
        cost_per_subscriber_monthly=6.00,
    )
    assert flag_lossing(tier)


def test_project_tier_no_churn():
    tier = Tier(
        name="Stable Tier",
        price_monthly=5.00,
        subscribers=10,
        platform="substack",
        churn_rate_monthly=0.0,
    )
    proj = project_tier(tier, months=3)
    assert len(proj) == 3
    for h in proj:
        assert h["starting_subscribers"] == 10


def test_project_tier_with_churn():
    tier = Tier(
        name="Churn Tier",
        price_monthly=5.00,
        subscribers=100,
        platform="substack",
        churn_rate_monthly=0.10,
    )
    proj = project_tier(tier, months=3)
    assert len(proj) == 3
    # subscribers drop each month
    assert proj[0]["starting_subscribers"] == 100
    assert proj[1]["starting_subscribers"] == 90
    assert proj[2]["starting_subscribers"] == 81  # 90 * 0.9


def test_project_tier_all_months_negative():
    tier = Tier(
        name="Deep Loss",
        price_monthly=2.00,
        subscribers=10,
        platform="substack",
        churn_rate_monthly=0.0,
        cost_per_subscriber_monthly=5.00,
    )
    proj = project_tier(tier, months=3)
    nets = [h["net"] for h in proj]
    assert all(n < 0 for n in nets)


def test_empty_benefits():
    tier = Tier(
        name="No Benefits",
        price_monthly=5.00,
        subscribers=10,
        platform="patreon",
    )
    assert tier.benefits == []
