"""Command-line interface for the membership-tier planner."""

import argparse
import json
import sys

from .model import Tier, compute_net, project_tier, flag_lossing
from .formatter import format_markdown, format_json
from .llm import draft_benefit_descriptions


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tier-planner",
        description=(
            "Plan Patreon / Substack membership tiers: prices, benefits, platform "
            "fees, churn scenarios, and net monthly income. Local-first; no API keys "
            "required. Not financial advice."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_calc = sub.add_parser("calculate", help="Project net income for tiers from a JSON file.")
    p_calc.add_argument("path", help="Path to a tiers JSON file (see docs/usage.md for the format).")
    p_calc.add_argument("--months", type=int, default=12, help="Months to project (default: 12).")
    p_calc.add_argument(
        "--output", help="Write report to this file instead of stdout (Markdown or JSON by extension)."
    )
    p_calc.add_argument(
        "--format", choices=["md", "json"], default=None,
        help="Force output format 'md' or 'json'; defaults to file extension.",
    )

    p_draft = sub.add_parser(
        "draft-benefits", help="Draft benefit descriptions using a local model (Ollama default)."
    )
    p_draft.add_argument("tier_name", help="Name of the tier (for context only).")
    p_draft.add_argument("--price", type=float, default=0.0, help="Monthly price in dollars.")
    p_draft.add_argument("--platform", default="substack", help="patreon or substack.")
    p_draft.add_argument("--context", default="", help="Extra context for the model.")
    p_draft.add_argument("--model", default=None, help="Model name (defaults to llama3.2).")
    p_draft.add_argument("--base-url", default=None, help="OpenAI-compatible endpoint (default Ollama).")

    p_check = sub.add_parser("check", help="Print whether each tier is loss-making.")
    p_check.add_argument("path", help="Path to a tiers JSON file.")

    return parser


def _load_tiers(path: str) -> list[Tier]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except FileNotFoundError as e:
        raise SystemExit(f"File not found: {path}") from e
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {path}: {e}") from e

    if isinstance(raw, dict):
        raw = raw.get("tiers", [])
    if not isinstance(raw, list):
        raise SystemExit(f"Expected a list of tiers in {path}")

    tiers = []
    for item in raw:
        tiers.append(
            Tier(
                name=str(item["name"]),
                price_monthly=float(item["price_monthly"]),
                subscribers=int(item["subscribers"]),
                platform=str(item["platform"]).lower(),
                plan=str(item.get("plan", "")),
                benefits=list(item.get("benefits", [])),
                cost_per_subscriber_monthly=float(item.get("cost_per_subscriber_monthly", 0.0)),
                churn_rate_monthly=float(item.get("churn_rate_monthly", 0.0)),
            )
        )
    return tiers


def run(argv=None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "calculate":
        tiers = _load_tiers(args.path)
        months = args.months
        fmt = args.format
        if fmt is None:
            fmt = "md"
        if fmt is None and args.output:
            ext = args.output.rsplit(".", 1)[-1].lower()
            fmt = "json" if ext == "json" else "md"

        text = format_markdown(tiers, months) if fmt == "md" else format_json(tiers, months)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"Wrote report to {args.output}")
        else:
            print(text)
        return 0

    if args.command == "draft-benefits":
        model = args.model
        try:
            text = draft_benefit_descriptions(
                tier_name=args.tier_name,
                price_monthly=args.price,
                platform=args.platform,
                extra_context=args.context,
                model=model,
                base_url=args.base_url,
            )
        except ConnectionError as e:
            print(str(e), file=sys.stderr)
            return 1
        except ValueError as e:
            print(str(e), file=sys.stderr)
            return 2
        print(text)
        return 0

    if args.command == "check":
        tiers = _load_tiers(args.path)
        for t in tiers:
            loss = flag_lossing(t)
            snap = compute_net(t)
            print(f"{t.name}: {'⚠️ LOSS-MAKING' if loss else '✅ Viable'} "
                  f"(net {snap['net']:+.2f}/month)")
        return 0

    parser.print_help()
    return 1


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
