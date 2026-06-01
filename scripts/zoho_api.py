#!/usr/bin/env python3
"""Generic Zoho API helper for the Zoho Expert plugin."""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path


def default_config_dir() -> Path:
    base = os.environ.get("CRM_EXPERT_CONFIG_DIR")
    if base:
        return Path(base).expanduser()
    return Path.home() / ".config" / "zoho-expert"


def load_env_file() -> None:
    env_path = default_config_dir() / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        name, value = stripped.split("=", 1)
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        if name and name not in os.environ:
            os.environ[name] = value


def default_token_path() -> Path:
    return default_config_dir() / "zoho-tokens.json"


def env(name: str, required: bool = True, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if required and not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value or ""


def accounts_url() -> str:
    return env("ZOHO_ACCOUNTS_URL", required=False, default="https://accounts.zoho.com").rstrip("/")


def post_form(url: str, fields: dict[str, str]) -> dict:
    data = urllib.parse.urlencode(fields).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Zoho token request failed: HTTP {exc.code}\n{details}") from exc
    return json.loads(body)


def load_tokens(token_path: Path) -> dict:
    if not token_path.exists():
        raise SystemExit(
            f"Token file not found: {token_path}\n"
            "Run scripts/zoho_oauth.py callback and auth-url to authorize Zoho first."
        )
    return json.loads(token_path.read_text(encoding="utf-8"))


def save_tokens(token_data: dict, token_path: Path) -> None:
    expires_in = int(token_data.get("expires_in", 3600))
    token_data["expires_at"] = (
        datetime.now(timezone.utc) + timedelta(seconds=max(expires_in - 60, 60))
    ).isoformat()
    token_path.parent.mkdir(parents=True, exist_ok=True)
    token_path.write_text(json.dumps(token_data, indent=2, sort_keys=True), encoding="utf-8")
    try:
        token_path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def is_expired(token_data: dict) -> bool:
    expires_at = token_data.get("expires_at")
    if not expires_at:
        return True
    try:
        parsed = datetime.fromisoformat(str(expires_at).replace("Z", "+00:00"))
    except ValueError:
        return True
    return parsed <= datetime.now(timezone.utc)


def refresh_tokens(token_data: dict, token_path: Path) -> dict:
    refresh_token = token_data.get("refresh_token") or env("ZOHO_REFRESH_TOKEN", required=False)
    if not refresh_token:
        raise SystemExit("Saved token has no refresh_token. Re-run OAuth with offline access.")
    refreshed = post_form(
        f"{accounts_url()}/oauth/v2/token",
        {
            "grant_type": "refresh_token",
            "client_id": env("ZOHO_CLIENT_ID"),
            "client_secret": env("ZOHO_CLIENT_SECRET"),
            "refresh_token": refresh_token,
        },
    )
    refreshed["refresh_token"] = refresh_token
    if token_data.get("api_domain") and "api_domain" not in refreshed:
        refreshed["api_domain"] = token_data["api_domain"]
    save_tokens(refreshed, token_path)
    return refreshed


def token_data_for_request(token_path: Path, refresh: bool = True) -> dict:
    token_data = load_tokens(token_path)
    if refresh and is_expired(token_data):
        token_data = refresh_tokens(token_data, token_path)
    if not token_data.get("access_token"):
        raise SystemExit("Saved token has no access_token. Re-run OAuth.")
    return token_data


def redacted_token_status(args: argparse.Namespace) -> None:
    token_path = Path(args.token_path).expanduser() if args.token_path else default_token_path()
    token_data = load_tokens(token_path)
    status = {
        "token_path": str(token_path),
        "has_access_token": bool(token_data.get("access_token")),
        "has_refresh_token": bool(token_data.get("refresh_token")),
        "api_domain": token_data.get("api_domain"),
        "expires_at": token_data.get("expires_at"),
        "expired": is_expired(token_data),
        "scope": token_data.get("scope"),
    }
    print(json.dumps(status, indent=2, sort_keys=True))


def make_url(token_data: dict, path_or_url: str, api_domain_override: str | None) -> str:
    parsed = urllib.parse.urlparse(path_or_url)
    if parsed.scheme and parsed.netloc:
        return path_or_url
    api_domain = api_domain_override or os.environ.get("ZOHO_API_DOMAIN") or token_data.get("api_domain")
    if not api_domain:
        raise SystemExit("No Zoho API domain found. Set ZOHO_API_DOMAIN or re-run OAuth.")
    return f"{str(api_domain).rstrip('/')}/{path_or_url.lstrip('/')}"


def read_body(path: str | None) -> bytes | None:
    if not path:
        return None
    return Path(path).expanduser().read_bytes()


def parse_header(value: str) -> tuple[str, str]:
    if ":" not in value:
        raise SystemExit(f"Invalid header {value!r}. Use 'Name: value'.")
    name, header_value = value.split(":", 1)
    name = name.strip()
    if not name:
        raise SystemExit(f"Invalid header {value!r}. Header name is empty.")
    return name, header_value.strip()


def request(args: argparse.Namespace) -> None:
    token_path = Path(args.token_path).expanduser() if args.token_path else default_token_path()
    token_data = token_data_for_request(token_path, refresh=not args.no_refresh)
    url = make_url(token_data, args.path_or_url, args.api_domain)
    body = read_body(args.json)
    headers = {
        "Authorization": f"Zoho-oauthtoken {token_data['access_token']}",
        "Accept": "application/json",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    for header in args.header or []:
        name, value = parse_header(header)
        headers[name] = value

    if args.dry_run:
        print(
            json.dumps(
                {
                    "dry_run": True,
                    "method": args.method.upper(),
                    "url": url,
                    "has_body": body is not None,
                },
                indent=2,
                sort_keys=True,
            )
        )
        return

    api_request = urllib.request.Request(url, data=body, headers=headers, method=args.method.upper())
    try:
        with urllib.request.urlopen(api_request, timeout=args.timeout) as response:
            response_body = response.read().decode("utf-8", errors="replace")
            status = response.status
            response_headers = dict(response.headers.items())
    except urllib.error.HTTPError as exc:
        response_body = exc.read().decode("utf-8", errors="replace")
        status = exc.code
        response_headers = dict(exc.headers.items())

    result = {
        "method": args.method.upper(),
        "url": url,
        "status": status,
        "content_type": response_headers.get("Content-Type"),
        "body": parse_json_or_text(response_body),
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    if status >= 400:
        raise SystemExit(1)


def parse_json_or_text(value: str) -> object:
    if not value:
        return None
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return value


def main(argv: list[str]) -> int:
    load_env_file()
    parser = argparse.ArgumentParser(description="Generic Zoho API helper for Zoho Expert.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    status_parser = subparsers.add_parser("token-status", help="Show redacted token metadata.")
    status_parser.add_argument("--token-path", help="Token JSON path.")
    status_parser.set_defaults(func=redacted_token_status)

    request_parser = subparsers.add_parser("request", help="Make an authenticated Zoho API request.")
    request_parser.add_argument("method", help="HTTP method, such as GET, POST, PUT, or DELETE.")
    request_parser.add_argument("path_or_url", help="Zoho API path or full URL.")
    request_parser.add_argument("--json", help="Path to a JSON request body.")
    request_parser.add_argument("--api-domain", help="Override Zoho API domain.")
    request_parser.add_argument(
        "--header",
        action="append",
        help="Additional HTTP header in 'Name: value' form. May be repeated.",
    )
    request_parser.add_argument("--token-path", help="Token JSON path.")
    request_parser.add_argument("--timeout", type=int, default=30)
    request_parser.add_argument("--dry-run", action="store_true")
    request_parser.add_argument("--no-refresh", action="store_true")
    request_parser.set_defaults(func=request)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

