# STATUS — tier-planner

## What was built

A small local-first Python CLI (`tier-planner`) that helps creators plan Patreon / Substack membership tiers instead of guessing prices in spreadsheets.

Features implemented:
- **Tier modeling**: price, subscribers, platform (patreon/substack), plan, benefits, cost per subscriber per month, churn rate per month.
- **Net monthly income**: gross revenue minus platform fee, payment processing (~2.9% + $0.30 per subscriber), and benefit delivery cost.
- **Churn scenarios**: month-by-month projection (default 12 months) applying compounding churn; starting vs ending subscribers each month.
- **Loss-making flags**: any projected month with negative net income marks the tier ⚠️ LOSS-MAKING.
- **Exports**: Markdown table report (`calculate --output report.md`) or JSON (`--format json`).
- **Optional benefit drafting**: `draft-benefits` calls a local model via an OpenAI-compatible endpoint (default Ollama at http://localhost:11434). No API keys required; optional step.
- **pytest suite**: 16 tests covering model math, CLI integration, and LLM helper behavior offline.
- **Documentation**: README.md, docs/usage.md, docs/financial-modeling.md (3040+ words total across Markdown docs, working local links).
- **License**: MIT License (Copyright (c) 2026 Asdale Dynamics, LLC).
- **idea.md**: quality-gate idea statement (VERDICT: BUILD).
- **STATUS.md**: this file.

## How to run it

```bash
# 1. Install (editable; no external dependencies beyond stdlib + pytest)
pip install -e .

# 2. Create a tiers JSON file (see docs/usage.md for the format)

# 3. Project income and write a Markdown report
tier-planner calculate tiers.json --months 12 --output report.md

# Or get JSON
tier-planner calculate tiers.json --format json

# 4. Check which tiers are loss-making
tier-planner check tiers.json

# 5. Draft benefit descriptions (requires Ollama or another OpenAI-compatible endpoint; optional)
tier-planner draft-benefits "Early Access" --price 5.00 --platform substack
```

Example `tiers.json`:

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

## Verification results

- **Tests**: `python3 -m pytest tests/` → 16 passed.
- **CLI end-to-end**: `calculate`, `check`, `draft-benefits` all run successfully against sample data; Markdown and JSON reports generate correctly; loss-making tiers are flagged.
- **Draft benefits without Ollama**: prints a clear, helpful message pointing to Ollama (graceful offline failure).
- **No API keys**: all code paths work without credentials; optional LLM step requires user-provided local endpoint.
- **Not financial advice**: disclaimers in README.md, docs/usage.md, docs/financial-modeling.md.

## Known gaps

- Optional LLM benefit drafting requires Ollama or another OpenAI-compatible endpoint to be installed/started locally; without it the feature degrades gracefully (clear error message).
- Platform-fee model uses fixed assumptions (Patreon Pro 8% / Premium 12% / Substack 10%); real fees may vary by plan, currency, and country.
- No `pyproject.toml` lockfile; `pip install -e .` uses setuptools and installs the package in editable mode.
- Not financial advice — results are estimates.

## Credits

Built by **Asdale Dynamics, LLC** (Dylan Asdale, founder). MIT License — Copyright (c) 2026 Asdale Dynamics, LLC.
