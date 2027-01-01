from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://mcp.getbuylo.com/ops/analytics?days=1")
    parser.add_argument("--token", required=True)
    parser.add_argument("--max-error-rate", type=float, default=0.05)
    parser.add_argument("--min-calls", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args(argv)

    try:
        payload = json.loads(_get(args.url, token=args.token, timeout=args.timeout))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        print(f"analytics check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    calls = sum(day.get("calls", 0) for day in payload.get("daily", []))
    errors = sum(day.get("errors", 0) for day in payload.get("daily", []))
    error_rate = errors / calls if calls else 0
    result = {"calls": calls, "errors": errors, "error_rate": error_rate}
    print(json.dumps(result, sort_keys=True))
    if calls >= args.min_calls and error_rate > args.max_error_rate:
        print(
            f"error rate {error_rate:.2%} exceeds {args.max_error_rate:.2%}",
            file=sys.stderr,
        )
        return 1
    return 0


def _get(url: str, *, token: str, timeout: float) -> str:
    request = Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "User-Agent": "buylo-analytics-check/1.0",
        },
    )
    with urlopen(request, timeout=timeout) as response:
        return response.read(256 * 1024).decode("utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
