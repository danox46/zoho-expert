#!/usr/bin/env python3
"""Zoho OAuth helper for the Zoho Expert plugin.

This script intentionally uses only the Python standard library so it can run
inside a local Codex environment without extra package setup.
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import stat
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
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


DEFAULT_SCOPES = (
    "aaaserver.profile.READ,"
    "ZohoCRM.modules.ALL,"
    "ZohoCRM.apis.READ,"
    "ZohoCRM.settings.ALL,"
    "ZohoCRM.org.ALL,"
    "ZohoCRM.users.ALL"
)


def default_token_path() -> Path:
    return default_config_dir() / "zoho-tokens.json"


def env(name: str, required: bool = True, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if required and not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value or ""


def accounts_url() -> str:
    return env("ZOHO_ACCOUNTS_URL", required=False, default="https://accounts.zoho.com").rstrip("/")


def redirect_uri() -> str:
    return env("ZOHO_REDIRECT_URI")


def client_id() -> str:
    return env("ZOHO_CLIENT_ID")


def client_secret() -> str:
    return env("ZOHO_CLIENT_SECRET")


def scopes() -> str:
    return env("ZOHO_SCOPES", required=False, default=DEFAULT_SCOPES)


def auth_url(args: argparse.Namespace) -> None:
    state = args.state or secrets.token_urlsafe(24)
    params = {
        "scope": scopes(),
        "client_id": client_id(),
        "response_type": "code",
        "access_type": "offline",
        "redirect_uri": redirect_uri(),
        "prompt": "consent",
        "state": state,
    }
    url = f"{accounts_url()}/oauth/v2/auth?{urllib.parse.urlencode(params)}"
    print("Open this URL and approve access:")
    print(url)
    print()
    print("Expected state:")
    print(state)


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


def save_tokens(token_data: dict, token_path: Path) -> None:
    if token_data.get("error"):
        raise SystemExit(f"Zoho token request failed: {token_data['error']}")
    if not token_data.get("access_token"):
        raise SystemExit("Zoho token request failed: response did not include an access_token.")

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
    print(f"Saved Zoho token data to {token_path}")


def exchange_code(code: str, token_path: Path) -> dict:
    token_data = post_form(
        f"{accounts_url()}/oauth/v2/token",
        {
            "grant_type": "authorization_code",
            "client_id": client_id(),
            "client_secret": client_secret(),
            "redirect_uri": redirect_uri(),
            "code": code,
        },
    )
    save_tokens(token_data, token_path)
    return token_data


class OAuthCallbackHandler(BaseHTTPRequestHandler):
    server_version = "CrmExpertZohoOAuth/0.1"

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        self.server.callback_params = params  # type: ignore[attr-defined]

        if "code" in params:
            message = "Zoho authorization received. You can return to Codex."
            self.send_response(200)
        else:
            message = "Zoho authorization did not include a code. Return to Codex for details."
            self.send_response(400)

        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(message.encode("utf-8"))

    def log_message(self, format: str, *args: object) -> None:
        return


def callback(args: argparse.Namespace) -> None:
    expected_state = args.state or os.environ.get("ZOHO_OAUTH_STATE")
    token_path = Path(args.token_path).expanduser() if args.token_path else default_token_path()
    server = HTTPServer((args.host, args.port), OAuthCallbackHandler)
    server.callback_params = None  # type: ignore[attr-defined]

    print(f"Listening for Zoho OAuth callback on http://{args.host}:{args.port}{args.path}")
    print(f"Your Zoho redirect URI should point to the public tunnel URL for {args.path}.")
    server.handle_request()

    params = server.callback_params  # type: ignore[attr-defined]
    if not params:
        raise SystemExit("No callback parameters received.")
    if "error" in params:
        raise SystemExit(f"Zoho returned an error: {params['error'][0]}")
    if expected_state and params.get("state", [""])[0] != expected_state:
        raise SystemExit("OAuth state mismatch. Do not use this authorization code.")
    code = params.get("code", [""])[0]
    if not code:
        raise SystemExit("No authorization code received.")
    exchange_code(code, token_path)


def refresh(args: argparse.Namespace) -> None:
    token_path = Path(args.token_path).expanduser() if args.token_path else default_token_path()
    if not token_path.exists():
        raise SystemExit(f"Token file not found: {token_path}")
    token_data = json.loads(token_path.read_text(encoding="utf-8"))
    refresh_token = token_data.get("refresh_token") or env("ZOHO_REFRESH_TOKEN")
    refreshed = post_form(
        f"{accounts_url()}/oauth/v2/token",
        {
            "grant_type": "refresh_token",
            "client_id": client_id(),
            "client_secret": client_secret(),
            "refresh_token": refresh_token,
        },
    )
    if refresh_token and "refresh_token" not in refreshed:
        refreshed["refresh_token"] = refresh_token
    if token_data.get("api_domain") and "api_domain" not in refreshed:
        refreshed["api_domain"] = token_data["api_domain"]
    save_tokens(refreshed, token_path)


def show(args: argparse.Namespace) -> None:
    token_path = Path(args.token_path).expanduser() if args.token_path else default_token_path()
    if not token_path.exists():
        raise SystemExit(f"Token file not found: {token_path}")
    token_data = json.loads(token_path.read_text(encoding="utf-8"))
    redacted = dict(token_data)
    for key in ("access_token", "refresh_token"):
        if key in redacted:
            value = str(redacted[key])
            redacted[key] = f"{value[:6]}...{value[-4:]}" if len(value) > 12 else "[redacted]"
    print(json.dumps(redacted, indent=2, sort_keys=True))


def main(argv: list[str]) -> int:
    load_env_file()
    parser = argparse.ArgumentParser(description="Zoho OAuth helper for Zoho Expert.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    auth_parser = subparsers.add_parser("auth-url", help="Print the Zoho authorization URL.")
    auth_parser.add_argument("--state", help="Optional OAuth state value.")
    auth_parser.set_defaults(func=auth_url)

    callback_parser = subparsers.add_parser("callback", help="Receive callback and exchange code.")
    callback_parser.add_argument("--host", default="127.0.0.1")
    callback_parser.add_argument("--port", type=int, default=8765)
    callback_parser.add_argument("--path", default="/oauth/zoho/callback")
    callback_parser.add_argument("--state", help="Expected OAuth state value.")
    callback_parser.add_argument("--token-path", help="Where to save token JSON.")
    callback_parser.set_defaults(func=callback)

    exchange_parser = subparsers.add_parser("exchange-code", help="Exchange an authorization code.")
    exchange_parser.add_argument("code", help="Authorization code from Zoho callback.")
    exchange_parser.add_argument("--token-path", help="Where to save token JSON.")
    exchange_parser.set_defaults(
        func=lambda args: exchange_code(
            args.code,
            Path(args.token_path).expanduser() if args.token_path else default_token_path(),
        )
    )

    refresh_parser = subparsers.add_parser("refresh", help="Refresh the Zoho access token.")
    refresh_parser.add_argument("--token-path", help="Token JSON path.")
    refresh_parser.set_defaults(func=refresh)

    show_parser = subparsers.add_parser("show", help="Show redacted saved token metadata.")
    show_parser.add_argument("--token-path", help="Token JSON path.")
    show_parser.set_defaults(func=show)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

