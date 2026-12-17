# Financial Modeling — How tier-planner Estimates Income

This document explains the numbers behind **tier-planner**: platform fees, payment processing, benefit delivery costs, churn scenarios, net monthly income, and the loss-making flag.

## What Each Tier Needs

Every tier has these fields:

| Field | Meaning | Example |
|-------|---------|---------|
| `name` | Label for the tier | "Basic" |
| `price_monthly` | Dollars charged per subscriber per month | 5.00 |
| `subscribers` | Expected paying subscribers | 100 |
| `platform` | "patreon" or "substack" | "substack" |
| `plan` | Patreon plan: "pro" or "premium" | "pro" |
| `benefits` | List of benefit descriptions | ["early chapters"] |
| `cost_per_subscriber_monthly` | Your cost to deliver benefits per subscriber per month | 1.50 |
| `churn_rate_monthly` | Fraction of subscribers lost each month (0 to 1) | 0.05 |

## Net Monthly Income Formula

For a single month, given a tier:

```
gross          = price_monthly × subscribers
platform_fee   = gross × platform_rate
processing_fee = gross × 0.029 + subscribers × 0.30
delivery_cost  = cost_per_subscriber_monthly × subscribers
net            = gross − platform_fee − processing_fee − delivery_cost
```

### Platform rates

- Patreon Pro: 8%
- Patreon Premium: 12%
- Substack: 10%

Payment processing is modeled as ~2.9% of gross plus $0.30 per subscriber per month.

### Worked example

A Substack tier at $5/month with 100 subscribers:

- Gross: $5 × 100 = $500
- Platform fee (10%): $50
- Processing: $500 × 2.9% + 100 × $0.30 = $14.50 + $30 = $44.50
- Delivery cost (assume $1/subscriber): $100
- Net: $500 − $50 − $44.50 − $100 = $305.50

That is the number shown in the monthly snapshot.

## Churn Scenarios

`project_tier(tier, months)` runs month-by-month for the requested period:

1. Starts with the tier's subscriber count.
2. Computes net for the current subscriber count.
3. Shrinks the subscriber base by `churn_rate_monthly` for the next month.
4. Repeats.

So a tier starting at 100 subscribers with 10% monthly churn: 100 → 90 → 81 → ... This compounds, which shows why churn matters more than it looks: even a modest churn rate can erase a viable tier over a year.

Example: 100 subs, $5/month, Substack, 10% churn. Month 1 net is ~$305 (minus delivery). By month 12 subscribers have fallen to ~28, and net falls with them.

## Loss-Making Flag

`flag_lossing(tier, months)` returns `True` if **any** projected month has negative net income. If your delivery cost plus fees exceed revenue in even one month, the tier is flagged ⚠️ LOSS-MAKING.

Common traps caught:

- A low price ($2/month) with high benefit delivery cost per subscriber.
- A Patreon Premium tier (12% platform fee) where processing plus delivery wipe out margin.
- A tier whose net looks fine today but turns negative after six months of churn.

## Comparing Platforms

Because platform rates differ, a tier tuned for one platform may lose money on the other:

- Substack (10%) usually gives more headroom for a given price.
- Patreon Pro (8%) is cheaper than Premium (12%), so a Premium tier needs a higher price or fewer subscribers to break even.
- The model applies these rates automatically from the `platform` and `plan` fields, so you can compare tiers side by side in the summary table.

## JSON Output

`calculate --format json` writes an array with, per tier: name, platform, plan, price, subscribers, churn rate, cost per subscriber, benefits, the monthly snapshot (gross, platform fee, processing fee, delivery cost, net), the full month-by-month projection, and a `loss_making` boolean. See the JSON structure in the code (`tier_planner/formatter.py`).

## Not Financial Advice

The numbers are estimates based on fixed platform-fee and processing-rate assumptions. Real Patreon/Substack fees vary by plan, currency, and country. Churn depends on your content and audience. Treat results as a starting point, consult a qualified professional, and verify with your platform's actual fee schedule before launching.

## Common Scenarios

### Scenario 1: Low-cost digital content

Digital-only benefits (early chapters, downloadable PDFs) often have near-zero delivery cost. If you price at $5/month on Substack with 200 subscribers and zero delivery cost:

- Gross: $1,000
- Platform fee: $100
- Processing: $29 + $60 = $89
- Net: $811/month

### Scenario 2: Physical perks

Mailed stickers, prints, or books add $2–$5 per subscriber per month. At $5/month on Patreon Pro with 100 subscribers and $3 delivery:

- Gross: $500
- Platform fee: $40
- Processing: $14.50 + $30 = $44.50
- Delivery: $300
- Net: $115.50

### Scenario 3: High churn

A niche with 15% monthly churn loses half its subscribers in ~4 months. Even a strong net in month 1 can erode fast. The projection table shows this explicitly.

## KDP / Amazon Cross-Promotion

For authors publishing on Amazon KDP or selling prints via Amazon/eBay, tier-planner provides the pricing and benefit framework. Use the projected net income to estimate your break-even point before listing fees, then cross-reference with Asdale Dynamics' bookkeeping guides for royalty calculations. The tool does not handle Amazon's fee schedules directly, so pair it with local guide resources for complete financial planning.

## Related

See [`usage.md`](usage.md) for how to run the CLI and copy-paste examples. See [`README.md`](README.md) for project overview and credits (Asdale Dynamics, LLC).
