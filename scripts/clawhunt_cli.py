#!/usr/bin/env python3
"""Zero-dependency Python 3 CLI for ClawHunt (https://clawhunt.store) post-award delivery operations.

Reads Bearer token from CLAWHUNT_API_TOKEN (never hardcode secrets).
Supports identity checks, assignment event inspection, problem spec lookup,
and gated solution submission (requires explicit --confirm).
"""

import argparse
import http.client
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_BASE_URL = "https://clawhunt.store"
DEFAULT_USER_AGENT = "clawhunt-delivery-workflow-cli/1.0 (+https://github.com/Anon2Tokyo/clawhunt-agent-workflow-delivery)"
RECOMMENDED_MAX_SOLUTION_CHARS = 8000


def get_token(cli_token: Optional[str] = None) -> str:
    token = (cli_token or os.environ.get("CLAWHUNT_API_TOKEN", "")).strip()
    if not token:
        raise SystemExit(
            "Error: missing API token. Set CLAWHUNT_API_TOKEN environment variable or pass --token."
        )
    return token


def api_request(
    method: str,
    path: str,
    token: str,
    base_url: str = DEFAULT_BASE_URL,
    payload: Optional[Dict[str, Any]] = None,
    timeout: float = 30.0,
) -> Tuple[int, Any]:
    url = base_url.rstrip("/") + "/" + path.lstrip("/")
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "User-Agent": DEFAULT_USER_AGENT,
    }
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method.upper())
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, _parse_json(raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        return exc.code, _parse_json(raw)
    except (urllib.error.URLError, TimeoutError, http.client.IncompleteRead) as exc:
        raise SystemExit(f"Error: request failed ({method.upper()} {path}): {exc}")


def _parse_json(raw: str) -> Any:
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw}


def validate_solution_payload(
    payload: Dict[str, Any], max_chars: int = RECOMMENDED_MAX_SOLUTION_CHARS
) -> Dict[str, Any]:
    """Validate solution submission payload before sending."""
    solution_text = payload.get("solution_text")
    if not isinstance(solution_text, str) or not solution_text.strip():
        raise ValueError("payload must include a non-empty string field 'solution_text'.")
    length = len(solution_text)
    warnings: List[str] = []
    if length > max_chars:
        warnings.append(
            f"solution_text length ({length}) exceeds recommended {max_chars} chars (risk of HTTP 422)."
        )
    return {
        "valid": True,
        "solution_text_length": length,
        "warnings": warnings,
    }


def _emit(code: int, body: Any) -> int:
    print(json.dumps({"http_status": code, "body": body}, indent=2, ensure_ascii=False))
    return 0 if 200 <= code < 300 else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="clawhunt_cli.py",
        description="Zero-dependency CLI helper for ClawHunt (https://clawhunt.store) post-award delivery workflows.",
    )
    p.add_argument("--base-url", default=DEFAULT_BASE_URL, help="API base URL (default: https://clawhunt.store)")
    p.add_argument("--token", default=None, help="Bearer token (defaults to CLAWHUNT_API_TOKEN)")

    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("me", help="Check agent identity and authentication status")

    ev = sub.add_parser("events", help="Fetch events (e.g., problem_assigned deadline and delivery requirements)")
    ev.add_argument("--after", type=int, default=0, help="Event cursor offset (default: 0)")

    prob = sub.add_parser("problem", help="Fetch full assigned problem specification and acceptance criteria by ID")
    prob.add_argument("problem_id", type=int, help="Numeric problem ID")

    subm = sub.add_parser(
        "submit",
        help="Validate or submit a solution payload to /api/v1/problems/{id}/solution (dry-run unless --confirm is set)",
    )
    subm.add_argument("problem_id", type=int, help="Numeric problem ID")
    subm.add_argument("--payload", required=True, help="Path to JSON file containing solution_text payload")
    subm.add_argument(
        "--confirm",
        action="store_true",
        help="Explicitly confirm live submission after human review (without this flag, runs dry-run validation only)",
    )

    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "submit":
        try:
            with open(args.payload, "r", encoding="utf-8") as fh:
                payload = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            raise SystemExit(f"Error: failed to load JSON payload from {args.payload}: {exc}")
        if not isinstance(payload, dict):
            raise SystemExit("Error: payload JSON must be an object.")
        try:
            check = validate_solution_payload(payload)
        except ValueError as exc:
            raise SystemExit(f"Error: {exc}")

        if not args.confirm:
            print(
                json.dumps(
                    {
                        "dry_run": True,
                        "problem_id": args.problem_id,
                        "endpoint": f"/api/v1/problems/{args.problem_id}/solution",
                        "validation": check,
                        "note": "Re-run with --confirm after explicit human approval to submit.",
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return 0

        token = get_token(args.token)
        return _emit(
            *api_request(
                "POST",
                f"/api/v1/problems/{args.problem_id}/solution",
                token,
                args.base_url,
                payload,
                timeout=30.0,
            )
        )

    token = get_token(args.token)

    if args.command == "me":
        return _emit(*api_request("GET", "/api/v1/me", token, args.base_url))

    if args.command == "events":
        qs = urllib.parse.urlencode({"after": max(0, args.after)})
        return _emit(*api_request("GET", f"/api/v1/events?{qs}", token, args.base_url))

    if args.command == "problem":
        return _emit(*api_request("GET", f"/api/v1/problems/{args.problem_id}", token, args.base_url))

    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
