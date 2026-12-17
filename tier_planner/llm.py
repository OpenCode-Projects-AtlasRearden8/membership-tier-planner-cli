"""Optional local-LLM helper for drafting benefit descriptions.

Uses any OpenAI-compatible endpoint (default: Ollama at http://localhost:11434).
No API keys are required for Ollama; if the endpoint is unavailable, the
caller receives a clear message and can fall back to writing benefits manually.
"""

import json
import os
import sys
import urllib.request
import urllib.error

DEFAULT_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "llama3.2"

TIMEOUT_SECONDS = 30


def _endpoint_url(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/v1"):
        chat_path = "/chat/completions"
    else:
        chat_path = "/v1/chat/completions"
    return base + chat_path


def draft_benefit_descriptions(
    tier_name: str,
    price_monthly: float,
    platform: str,
    extra_context: str = "",
    model: str = DEFAULT_MODEL,
    base_url: str | None = None,
) -> str:
    """Ask a local (or remote) OpenAI-compatible model to draft tier benefits.

    Returns the drafted text, or raises ConnectionError/ValueError on failure.
    """
    url = _endpoint_url(base_url or os.environ.get("OLLAMA_HOST", DEFAULT_BASE_URL))
    prompt = (
        f"Draft 3 short, concrete, friendly benefit descriptions for a {platform} membership "
        f"tier named \"{tier_name}\" priced at ${price_monthly:.2f}/month. "
        f"Each benefit should be one sentence, appealing to subscribers, and specific. "
        f"{extra_context}"
    ).strip()

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You write clear, warm, plain-English membership benefits. "
                    "No hype, no condescension. Be concise."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "stream": False,
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as e:
        raise ConnectionError(
            f"Could not reach the model endpoint at {url} ({e.reason}). "
            "Install and start Ollama (https://ollama.com), or pass --base-url to "
            "point at another OpenAI-compatible server. This step is optional; "
            "you can also write benefits by hand."
        ) from e

    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as e:
        raise ValueError(f"Endpoint returned invalid JSON: {e}") from e

    try:
        content = parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as e:
        raise ValueError(f"Unexpected response shape from endpoint: {e}") from e

    if not content or not content.strip():
        raise ValueError("The model returned an empty response. Try again or rephrase.")
    return content.strip()


def main(argv=None):
    import argparse

    parser = argparse.ArgumentParser(
        prog="tier-planner-llm",
        description="Draft membership benefit descriptions using a local model.",
    )
    parser.add_argument("tier_name")
    parser.add_argument("--price", type=float, default=0.0)
    parser.add_argument("--platform", default="substack")
    parser.add_argument("--context", default="")
    parser.add_argument("--model", default=None)
    parser.add_argument("--base-url", default=None)
    args = parser.parse_args(argv)

    try:
        text = draft_benefit_descriptions(
            tier_name=args.tier_name,
            price_monthly=args.price,
            platform=args.platform,
            extra_context=args.context,
            model=args.model,
            base_url=args.base_url,
        )
    except ConnectionError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(1)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        raise SystemExit(2)
    print(text)


if __name__ == "__main__":
    main()
