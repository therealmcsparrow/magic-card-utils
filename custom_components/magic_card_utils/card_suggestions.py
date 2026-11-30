"""Read-only list of the user's card-suggestion templates.

The templates live in ``<config>/magic-card/card-suggestions/<domain>/<file>.yaml``. Magic Card offers
them in Home Assistant's card picker. The folder is read fresh on every call and never written.
"""

from __future__ import annotations

import datetime
import logging
from pathlib import Path
import re
from typing import Any

import voluptuous as vol
import yaml

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

CMD_CARD_SUGGESTIONS_LIST = f"{DOMAIN}/card_suggestions/list"

MAX_FILE_BYTES = 64 * 1024
MAX_FILES = 500

_DOMAIN_RE = re.compile(r"^[a-z0-9_]+$")
_FILE_RE = re.compile(r"^[A-Za-z0-9 _.-]+\.ya?ml$")


def _json_safe(value: Any) -> Any:
    """Turn parsed YAML into plain JSON types (dates become ISO strings, keys become strings)."""
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_json_safe(v) for v in value]
    if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
        return value.isoformat()
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if value is None or isinstance(value, (str, bool, int, float)):
        return value
    return str(value)


def _is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root)
    except (ValueError, OSError):
        return False
    return True


def _read_template(path: Path) -> dict[str, Any]:
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise ValueError("file is larger than 64 KiB")
    with path.open("rb") as handle:
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("file is larger than 64 KiB")
    try:
        # safe_load has no !include, !secret or !env_var constructors, so those tags fail to parse.
        data = yaml.safe_load(raw.decode("utf-8"))
    except UnicodeDecodeError:
        raise ValueError("file is not UTF-8 text") from None
    except yaml.YAMLError as err:
        problem = getattr(err, "problem", None) or "invalid YAML"
        mark = getattr(err, "problem_mark", None)
        where = f" (line {mark.line + 1})" if mark is not None else ""
        raise ValueError(f"{problem}{where}") from None
    if not isinstance(data, dict):
        raise ValueError("the top level must be a mapping")
    return _json_safe(data)


def scan_card_suggestions(root: Path) -> dict[str, list[dict[str, Any]]]:
    """Blocking: read every template under root. Run in the executor."""
    templates: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    if not root.is_dir():
        return {"templates": templates, "errors": errors}
    real_root = root.resolve()
    count = 0

    try:
        domains = sorted(p for p in root.iterdir() if _DOMAIN_RE.match(p.name))
    except OSError:
        return {"templates": templates, "errors": errors}

    for domain_dir in domains:
        if not domain_dir.is_dir() or not _is_inside(domain_dir, real_root):
            continue
        try:
            files = sorted(p for p in domain_dir.iterdir() if _FILE_RE.match(p.name) and not p.name.startswith("."))
        except OSError:
            continue
        for file_path in files:
            if not file_path.is_file() or not _is_inside(file_path, real_root):
                continue
            if count >= MAX_FILES:
                errors.append({"path": "", "error": f"more than {MAX_FILES} files, the rest are skipped"})
                return {"templates": templates, "errors": errors}
            count += 1
            rel = f"{domain_dir.name}/{file_path.name}"
            try:
                template = _read_template(file_path)
            except (OSError, ValueError) as err:
                errors.append({"path": rel, "error": str(err)})
                continue
            templates.append({"domain": domain_dir.name, "file": file_path.name, "template": template})

    return {"templates": templates, "errors": errors}


# Not admin only: the card picker is used by every user who can edit a dashboard.
@websocket_api.websocket_command({vol.Required("type"): CMD_CARD_SUGGESTIONS_LIST})
@websocket_api.async_response
async def ws_card_suggestions_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the user's card-suggestion templates. Any authenticated user."""
    root = Path(hass.config.path("magic-card", "card-suggestions"))
    result = await hass.async_add_executor_job(scan_card_suggestions, root)
    connection.send_result(msg["id"], result)


@callback
def async_register_card_suggestions(hass: HomeAssistant) -> None:
    """Register the command once per Home Assistant run."""
    flag = f"{DOMAIN}_card_suggestions_ws_registered"
    if not hass.data.get(flag, False):
        websocket_api.async_register_command(hass, ws_card_suggestions_list)
        hass.data[flag] = True
