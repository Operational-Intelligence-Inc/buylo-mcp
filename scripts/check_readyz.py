from __future__ import annotations

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://mcp.getbuylo.com/readyz")
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args(argv)

    try:
        body, status = _get(args.url, timeout=args.timeout)
        payload = json.loads(body)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        print(f"readyz check failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    if status != 200 or payload.get("ready") is not True:
        print(f"readyz not ready: status={status} body={payload}", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "ready": True,
                "data_mode": payload.get("data_mode"),
                "snapshot_id": payload.get("snapshot_id"),
                "dataset_generated_on": payload.get("dataset_generated_on"),
            },
            sort_keys=True,
        )
    )
    return 0


def _get(url: str, *, timeout: float) -> tuple[str, int]:
    request = Request(url, headers={"User-Agent": "buylo-uptime-check/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read(64 * 1024).decode("utf-8"), response.status


if __name__ == "__main__":
    raise SystemExit(main())
