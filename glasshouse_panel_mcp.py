# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "httpx2>=2.10,<3"]
# ///
"""GlassHouse AI Panel MCP server.

Runs on your own computer and lets an AI agent manage your company's API keys
in the GlassHouse AI Panel with your own rights.

    GLASSHOUSE_PANEL_TOKEN  required, an access token from your Profile page
    GLASSHOUSE_PANEL_URL    optional, https://panel.glasshouse.com.tr by default
    GLASSHOUSE_KEY_DIR      optional, where new API keys are saved
                            (~/.glasshouse/keys by default)

    uv run --script glasshouse_panel_mcp.py
"""

from __future__ import annotations

import os
import re
import sys
import uuid
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlsplit

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

VERSION = "1.0.1"
PANEL_URL = os.environ.get("GLASSHOUSE_PANEL_URL", "https://panel.glasshouse.com.tr").rstrip("/")
KEY_DIR = Path(os.environ.get("GLASSHOUSE_KEY_DIR", "~/.glasshouse/keys")).expanduser()

READ = ToolAnnotations(read_only_hint=True)
WRITE = ToolAnnotations(read_only_hint=False, destructive_hint=False)
DESTROY = ToolAnnotations(read_only_hint=False, destructive_hint=True)

server = MCPServer(
    "glasshouse-panel",
    version=VERSION,
    instructions=(
        "Manages API keys in the GlassHouse AI Panel. Call list_teams first, since every key belongs to a team. "
        "Budgets are in US dollars. Ask the user before you change or delete a key. "
        "A new key is saved to a file on this computer. Give the user the file's path and do not open the file."
    ),
)


def call(method: str, path: str, *, params: dict[str, Any] | None = None, body: dict[str, Any] | None = None) -> Any:
    """One request to the panel. Redirects are not followed, so the token goes to the panel only."""
    try:
        response = httpx2.request(
            method,
            f"{PANEL_URL}/api{path}",
            params=params,
            json=body,
            headers={
                "Authorization": f"Bearer {os.environ['GLASSHOUSE_PANEL_TOKEN'].strip()}",
                "User-Agent": f"glasshouse-panel-mcp/{VERSION}",
            },
            timeout=60,
        )
    except httpx2.HTTPError as error:
        raise ToolError(f"The panel could not be reached ({type(error).__name__}).") from None
    try:
        data = response.json()
    except ValueError:
        raise ToolError(f"The panel gave an unexpected answer (HTTP {response.status_code}).") from None
    if response.is_success:
        return data
    detail = data.get("detail") if isinstance(data, dict) else None
    if response.status_code == 401:
        raise ToolError("The access token is not valid. It may have expired. Create a new one on the Profile page.")
    if detail == "consent required":
        raise ToolError("Please sign in to the panel once and accept the updated legal texts.")
    raise ToolError(f"The panel refused the request (HTTP {response.status_code}). {detail}")


def segment(value: str) -> str:
    """An id for a URL path. Only a UUID passes, so it cannot name another path."""
    try:
        return str(uuid.UUID(value))
    except ValueError:
        raise ToolError(f"{value!r} is not an id. Use the ids from list_teams and list_api_keys.") from None


def given(**fields: Any) -> dict[str, Any]:
    return {name: value for name, value in fields.items() if value is not None}


@server.tool(annotations=READ)
def list_teams() -> dict[str, Any]:
    """List the teams you can see, with their budgets and spend."""
    return call("GET", "/teams")


@server.tool(annotations=READ)
def list_api_keys(team_id: str) -> dict[str, Any]:
    """List a team's API keys with budget, spend and expiry. The key values are never shown."""
    return call("GET", f"/teams/{segment(team_id)}/keys")


@server.tool(annotations=READ)
def list_models() -> dict[str, Any]:
    """List the models your company can use, with prices and limits."""
    return call("GET", "/models/catalogue")


@server.tool(annotations=READ)
def get_usage_summary() -> dict[str, Any]:
    """Show this month's budget and spend for the company."""
    return call("GET", "/usage/summary")


@server.tool(annotations=READ)
def get_usage_history(
    from_date: str, to_date: str, group: Literal["service", "key", "model", "tag"] = "model"
) -> dict[str, Any]:
    """Show daily spend, tokens and requests. Dates are YYYY-MM-DD, at most 31 days and within the last 90."""
    return call("GET", "/usage/history", params={"from": from_date, "to": to_date, "group": group})


@server.tool(annotations=WRITE)
def create_api_key(
    team_id: str,
    name: str,
    days: int = 90,
    max_budget_usd: float | None = None,
    models: list[str] | None = None,
) -> dict[str, Any]:
    """Create an API key in a team and save it to a file on this computer.

    Without models the key can use every model of its team. The result holds
    the file's path, not the key.
    """
    team = segment(team_id)
    # The folder is tried first: a key can be read from the panel only once.
    try:
        KEY_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
        path = KEY_DIR / f"{re.sub(r'[^A-Za-z0-9_-]+', '-', name).strip('-') or 'key'}-{uuid.uuid4().hex[:8]}.key"
        handle = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except OSError as error:
        raise ToolError(f"No key was created, because {KEY_DIR} cannot be written to ({error.strerror}).") from None
    created: dict[str, Any] = {}
    saved = False
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            created = call(
                "POST",
                f"/teams/{team}/keys",
                body=given(
                    key_alias=name,
                    duration=f"{days}d",
                    max_budget=None if max_budget_usd is None else str(max_budget_usd),
                    models=models,
                ),
            )
            file.write(call("POST", "/keys/reveal", body={"reveal_token": created["reveal_token"]})["key"] + "\n")
        saved = True
    except (ToolError, OSError, LookupError, TypeError) as error:
        expected = isinstance(error, (ToolError, OSError))
        if not created and expected:
            raise
        key_id = created.get("key_id") if isinstance(created, dict) else None
        raise ToolError(
            f"The key {name} ({key_id or 'find its id with list_api_keys'}) was created but could not be saved. "
            f"Delete it and create a new one. {error if expected else 'The panel gave an incomplete answer.'}"
        ) from None
    finally:
        if not saved:
            path.unlink(missing_ok=True)
    return {
        "key_id": created.get("key_id"),
        "name": name,
        "expires_at": created.get("expires_at"),
        "saved_to": str(path),
    }


@server.tool(annotations=DESTROY)
def update_api_key(
    key_id: str,
    max_budget_usd: float | None = None,
    days: int | None = None,
    models: list[str] | None = None,
) -> dict[str, Any]:
    """Change a key's budget, models or expiry. Days count from today. Only what you give changes."""
    body = given(
        max_budget=None if max_budget_usd is None else str(max_budget_usd),
        duration=None if days is None else f"{days}d",
        models=models,
    )
    if not body:
        raise ToolError("Give at least one thing to change.")
    return call("PATCH", f"/keys/{segment(key_id)}", body=body)


@server.tool(annotations=DESTROY)
def delete_api_key(key_id: str) -> dict[str, Any]:
    """Delete an API key for good. Applications that use it stop working at once."""
    return call("DELETE", f"/keys/{segment(key_id)}")


def main() -> None:
    if not os.environ.get("GLASSHOUSE_PANEL_TOKEN", "").strip():
        sys.exit("Set GLASSHOUSE_PANEL_TOKEN to an access token from your Profile page in the panel.")
    url = urlsplit(PANEL_URL)
    if url.scheme != "https" and url.hostname not in ("localhost", "127.0.0.1"):
        sys.exit("GLASSHOUSE_PANEL_URL must start with https://")
    server.run()


if __name__ == "__main__":
    main()
