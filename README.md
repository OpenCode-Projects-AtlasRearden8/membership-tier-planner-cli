# tier-planner — Plan Patreon / Substack Membership Tiers

A small local-first Python CLI for creators who are planning their first **Patreon** or **Substack membership tiers**. Instead of guessing prices in a spreadsheet, this tool models price, benefits, platform fees, payment processing, delivery cost, and subscriber churn side by side, estimates net monthly income, flags loss-making tiers, and exports Markdown or JSON reports.

Built for **Dylan Asdale, founder of ASDALE DYNAMICS, LLC** (Indiana, formed Oct 2026), from *The Massive AI Manual* and hub site `dylanasdale.github.io`. The goal is beginner-friendly, plain-English step-by-step guidance on how to run AI tools, agents/MCP, local AI, free coding, GitHub, automation, privacy, open-source apps/templates, book publishing, marketing/reselling, life-admin helpers, healthcare-worker AI aids (education only), and fun extras like FFXIV and chess tools.

## Quick Start

```bash
# Install the package (editable, no external dependencies beyond stdlib + pytest)
pip install -e .

# Run the full projection from a JSON file of your tiers
tier-planner calculate my-tiers.json --months 12 --output report.md

# Or get JSON instead
tier-planner calculate my-tiers.json --format json

# Check which tiers are loss-making
tier-planner check my-tiers.json

# Draft benefit descriptions using Ollama (optional, no API keys needed)
tier-planner draft-benefits "Early Access" --price 5.00 --platform substack
```

All commands work without any API keys. The optional OpenAI-compatible endpoint defaults to **Ollama at http://localhost:11434**; if that isn't running, the tool tells you to install Ollama or writes benefits by hand.

## What It Does

1. **Models tier economics.** For every tier you define (`name`, `price_monthly`, `subscribers`, `platform` = patreon/substack, `plan`, `benefits`, `cost_per_subscriber_monthly`, `churn_rate_monthly`), it computes gross revenue, platform fee, payment-processing fee, delivery cost, and net monthly income.
2. **Projects over time.** Applies the monthly churn rate to see how subscribers decline month by month and shows the net income each month.
3. **Flags loss-making tiers.** If any projected month has negative net income, the tier is marked ⚠️ LOSS-MAKING so you can re-price or trim benefits before launching.
4. **Exports.** `calculate` writes either a Markdown table report or a JSON array to a file.
5. **Drafts benefits.** `draft-benefits` asks a local model (default Ollama) for three short, concrete, friendly benefit sentences per tier. No API keys required.

## Files & Structure

```
tier_planner/
├── __init__.py          # public API imports
├── model.py             # Tier dataclass, compute_net(), project_tier(), flag_lossing()
├── cli.py               # argparse CLI: calculate, draft-benefits, check
├── formatter.py         # format_markdown() / format_json()
└── llm.py               # draft_benefit_descriptions() -> local model call
tests/
├── test_model.py        # unit tests for model functions
├── test_cli.py          # CLI integration tests
└── test_llm.py          # LLM helper test (mocked offline)
docs/
├── usage.md             # command reference with copy-paste examples
└── financial-modeling.md # churn scenarios, net-income estimation, loss flags
LICENSE                 # MIT License (Copyright (c) 2026 Asdale Dynamics, LLC)
idea.md                 # quality-gate idea statement
STATUS.md               # build status
README.md               # this file
```

## Usage Commands (copy-paste)

### Calculate projections

```bash
tier-planner calculate tiers.json --months 12 --output report.md
# or JSON
tier-planner calculate tiers.json --format json > tiers-report.json
```

Input `tiers.json`:

```json
{
  "tiers": [
    {
      "name": "Basic",
      "price_monthly": 5.00,
      "subscribers": 100,
      "platform": "substack"
    }
  ]
}
```

Required per tier: `name`, `price_monthly`, `subscribers`, `platform` (patreon or substack).

Optional per tier: `plan` ("pro"/"premium" for patreon), `benefits` (list of strings), `cost_per_subscriber_monthly`, `churn_rate_monthly`.

Report output (Markdown) includes:

- A summary table with monthly net income per tier and a ✅ Viable / ⚠️ LOSS-MAKING flag.
- A month-by-month projection table showing starting subscribers, ending subscribers, gross, platform fee, processing fee, delivery cost, and net for each tier.
- A concluding note reminding you this is not financial aid and to verify with your platform's actual fee schedule.

#### Calculate with custom churn and delivery cost

You can also set `churn_rate_monthly` and `cost_per_subscriber_monthly` inside the JSON if you know your own numbers:

```json
{
  "tiers": [
    {
      "name": "Basic",
      "price_monthly": 5.00,
      "subscribers": 100,
      "platform": "substack",
      "churn_rate_monthly": 0.05,
      "cost_per_subscriber_monthly": 1.00
    }
  ]
}
```

Run:

```bash
python -m tier_planner.cli calculate /path/to/tiers.json --months 24
```

### Check loss-making tiers

```bash
tier-planner check tiers.json
```

Output:

```
Basic Substack: ✅ Viable (net +405.50/month)
Loss Tier: ⚠️ LOSS-MAKING (net -91.16/month)
```

### Draft benefit descriptions

```bash
tier-planner draft-benefits "Early Access" --price 5.00 --platform substack
# Optional: custom model, context, base URL
tier-planner draft-benefits "Premium" --price 15.00 --platform patreon --context "include early chapter access and private Discord"
```

If Ollama isn't running, the tool prints a friendly message telling you to start Ollama or point it at another server. This step is optional; you can write benefits yourself.

## Worked Example

Save this as `tiers.json`:

```json
{
  "tiers": [
    {
      "name": "Basic",
      "price_monthly": 5.00,
      "subscribers": 100,
      "platform": "substack"
    },
    {
      "name": "Pro Patreon",
      "price_monthly": 10.00,
      "subscribers": 200,
      "platform": "patreon",
      "plan": "pro",
      "benefits": ["early chapters", "VIP Q&A"],
      "cost_per_subscriber_monthly": 1.50
    },
    {
      "name": "Loss Tier",
      "price_monthly": 2.00,
      "subscribers": 20,
      "platform": "substack",
      "cost_per_subscriber_monthly": 6.00
    }
  ]
}
```

Run:

```bash
tier-planner calculate tiers.json --months 12 --output report.md
```

```bash
tier-planner check tiers.json
```

Expected results: Basic is viable ($405.50/month), Pro Patreon is viable ($1,422.00/month), Loss Tier is loss-making ($-91.16/month). That negative tier is exactly the kind of trap this tool is designed to catch before you launch.

### Interpreting the report

- ✅ Viable = net monthly income is positive.
- ⚠️ LOSS-MAKING = at least one projected month has negative net income; consider re-pricing or trimming benefits.

### Not Financial Advice

> This project is **not financial advice**. The outputs are modeling estimates based on assumed churn rates and fixed fees. Actual platform fees differ between Patreon and Substack; payment processing varies by country; and churn depends on your niche. Use results as a starting point, not a guarantee.

### Booking & Marketing

If you want to publish your books through KDP or Amazon, tier-planner supplies the pricing and benefit data to build a table of contents, cover price, and royalty estimates. It does not handle ISBNs or distribution, so pair it with a local guide like dylanasdale.github.io for those steps.

## Credits

- **Asdale Dynamics, LLC** — founder Dylan Asdale, registered nurse turned AI author. Creator of *The Massive AI Manual* and hub site dylanasdale.github.io.
- Built under the **MIT License** (see [LICENSE](LICENSE)).

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|--------------|-----|
| `File not found` | Wrong path to tiers JSON | Run from the folder containing the file, or use an absolute path |
| `Invalid JSON` | tiers.json is not valid JSON | Validate with a JSON linter before running |
| `Could not reach the model endpoint` | Ollama not running during `draft-benefits` | Install Ollama at https://ollama.com, or point `--base-url` at another OpenAI-compatible server (optional step) |

## License

See `LICENSE`.
