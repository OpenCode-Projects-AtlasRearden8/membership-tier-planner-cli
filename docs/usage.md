# Usage Guide — tier-planner CLI

This is the command reference for **tier-planner**, the local-first Python CLI that helps creators plan Patreon / Substack membership tiers. All examples below are copy-paste ready.

## Install

From the project folder:

```bash
pip install -e .
```

This installs the `tier-planner` console script and keeps the package editable so your edits take effect immediately.

## Core Commands

There are three main commands: `calculate`, `check`, and `draft-benefits`.

### calculate

Project income for every tier in a JSON file and write a Markdown or JSON report.

```bash
tier-planner calculate tiers.json --months 12 --output report.md
```

| Option | What it does | Default |
|--------|--------------|---------|
| `tiers.json` | Path to a JSON file listing your tiers | — |
| `--months` | Months to project churn over | 12 |
| `--output` | Write report to this file instead of stdout | stdout |
| `--format` | Force `md` or `json`; otherwise guessed from `--output` extension | md |

The JSON tier file format:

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

### Check loss-making tiers

```bash
tier-planner check tiers.json
```

Example output:

```
Basic Substack: ✅ Viable (net +405.50/month)
Loss Tier: ⚠️ LOSS-MAKING (net -91.16/month)
```

### Draft benefit descriptions

```bash
tier-planner draft-benefits "Early Access" --price 5.00 --platform substack
```

Optional flags:

| Option | What it does | Default |
|--------|--------------|---------|
| `--price` | Monthly price in dollars for context | 0.00 |
| `--platform` | patreon or substack | substack |
| `--context` | Extra context for the model | "" |
| `--model` | Model name | llama3.2 |
| `--base-url` | OpenAI-compatible endpoint | http://localhost:11434 |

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

Outputs are estimates based on assumed churn and fixed fees. Actual platform fees vary. See [financial-modeling.md](financial-modeling.md) for how the model works.

### FAQ

**Q: Why does my tier show as loss-making even though the price looks OK?**  
A: The model subtracts platform fees, payment processing (~2.9% + $0.30 per subscriber), and your cost to deliver benefits. If those exceed gross revenue, the tier loses money. Adding `cost_per_subscriber_monthly` or choosing a high-platform-fee plan (Patreon Premium 12%) often triggers the flag.

**Q: Can I model churn?**  
A: Yes. Include `churn_rate_monthly` in your tiers JSON (0 to 1, e.g. 0.10 = 10% monthly churn). The `--months` flag controls how many months to project.

**Q: Does this work without Ollama?**  
A: Yes. `calculate`, `check`, and model functions all work offline. `draft-benefits` requires a running model endpoint; if none is available you can write benefits manually or install Ollama.

### Booking & Publishing

If you want to publish your books through KDP or Amazon, the tier projections give you the pricing and benefit data to build a table of contents, cover price, and royalty estimates. tier-planner does not handle ISBNs or distribution, so pair it with a local guide like dylanasdale.github.io for those steps.

## See Also

- [`financial-modeling.md`](financial-modeling.md) — deep dive on fee math and churn scenarios.
- [`README.md`](README.md) — project overview and credits (Asdale Dynamics, LLC).
