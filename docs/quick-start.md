# Quick Start — tier-planner

This is the quick-start guide for **tier-planner**, the Python CLI that helps creators plan Patreon / Substack membership tiers.

## Install

```bash
pip install -e .
```

## Your first projection

1. Save your tier definitions to a JSON file, e.g. `tiers.json`:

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

2. Run the projection:

```bash
tier-planner calculate tiers.json --output report.md
```

3. Check for loss-making tiers:

```bash
tier-planner check tiers.json
```

4. (Optional) Draft benefit descriptions using your local model:

```bash
tier-planner draft-benefits "Basic" --price 5.00 --platform substack
```

## What the reports show

- **Markdown report** (`report.md`): A summary table with monthly net income per tier, a ✅ Viable / ⚠️ LOSS-MAKING flag, and a month-by-month projection table.
- **JSON report** (`--format json`): An array of per-tier data including gross, platform fee, processing fee, delivery cost, net, and a full month-by-month projection.

## FAQ

**Q: Why is my tier flagged as loss-making?**  
A: The model subtracts platform fees (8% Patreon Pro / 12% Premium / 10% Substack), payment processing (~2.9% + $0.30 per subscriber), and your cost to deliver benefits. If those exceed gross revenue, the tier loses money.

**Q: Can I model churn?**  
A: Yes. Include `churn_rate_monthly` in your tiers JSON (0 to 1, e.g. 0.10 = 10% monthly churn). The `--months` flag controls how many months to project.

**Q: Does this work without Ollama?**  
A: Yes. `calculate`, `check`, and model functions all work offline. `draft-benefits` requires a running model endpoint; if none is available you can write benefits manually or install Ollama at https://ollama.com.

## See Also

- [`financial-modeling.md`](financial-modeling.md) — deep dive on fee math and churn scenarios.
- [`usage.md`](usage.md) — command reference with copy-paste examples.
- [`README.md`](README.md) — project overview and credits (Asdale Dynamics, LLC).
