"""The card_suggestions/list WebSocket command, through the real WS layer."""

import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.magic_card_utils.card_suggestions import (
    CMD_CARD_SUGGESTIONS_LIST,
    MAX_FILES,
    async_register_card_suggestions,
)
from custom_components.magic_card_utils.const import DOMAIN


@pytest.fixture
def root(hass: HomeAssistant, tmp_path) -> Path:
    hass.config.config_dir = str(tmp_path)
    return tmp_path / "magic-card" / "card-suggestions"


@pytest.fixture
async def setup(hass: HomeAssistant, root):
    MockConfigEntry(domain=DOMAIN, data={}).add_to_hass(hass)
    assert await async_setup_component(hass, "websocket_api", {})
    async_register_card_suggestions(hass)
    async_register_card_suggestions(hass)


def put(root: Path, rel: str, text: str | bytes) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(text, bytes):
        path.write_bytes(text)
    else:
        path.write_text(text, encoding="utf-8")
    return path


async def call(hass, hass_ws_client, token=None) -> dict:
    client = await (hass_ws_client(hass, token) if token else hass_ws_client(hass))
    await client.send_json_auto_id({"type": CMD_CARD_SUGGESTIONS_LIST})
    res = await client.receive_json()
    assert res["success"], res
    return res["result"]


async def test_missing_folder(hass, setup, root, hass_ws_client):
    assert await call(hass, hass_ws_client) == {"templates": [], "errors": []}


async def test_sorted_by_domain_then_file(hass, setup, root, hass_ws_client):
    put(root, "sensor/a.yaml", "type: gauge\n")
    put(root, "light/20-b.yml", "name: B\n")
    put(root, "light/10-glow.yaml", "name: Glow\nwhen: 2026-11-30\nnested: {k: [1, 2]}\n")
    result = await call(hass, hass_ws_client)
    assert result["errors"] == []
    assert [(t["domain"], t["file"]) for t in result["templates"]] == [
        ("light", "10-glow.yaml"),
        ("light", "20-b.yml"),
        ("sensor", "a.yaml"),
    ]
    glow = result["templates"][0]["template"]
    assert glow["when"] == "2026-11-30"
    assert glow["nested"] == {"k": [1, 2]}
    json.dumps(result)


async def test_non_admin_can_read(hass, setup, root, hass_ws_client, hass_read_only_access_token):
    put(root, "light/a.yaml", "x: 1\n")
    result = await call(hass, hass_ws_client, hass_read_only_access_token)
    assert len(result["templates"]) == 1


async def test_reads_fresh_every_call(hass, setup, root, hass_ws_client):
    put(root, "light/a.yaml", "x: 1\n")
    assert len((await call(hass, hass_ws_client))["templates"]) == 1
    put(root, "light/b.yaml", "x: 2\n")
    assert len((await call(hass, hass_ws_client))["templates"]) == 2


async def test_bad_names_skipped_silently(hass, setup, root, hass_ws_client):
    put(root, "Light/a.yaml", "x: 1\n")
    put(root, "light-x/a.yaml", "x: 1\n")
    put(root, "light/bad$name.yaml", "x: 1\n")
    put(root, "light/.hidden.yaml", "x: 1\n")
    put(root, "light/notes.txt", "x: 1\n")
    put(root, "light/deeper/a.yaml", "x: 1\n")
    put(root, "top.yaml", "x: 1\n")
    put(root, "light/ok.yaml", "x: 1\n")
    result = await call(hass, hass_ws_client)
    assert result["errors"] == []
    assert [(t["domain"], t["file"]) for t in result["templates"]] == [("light", "ok.yaml")]


async def test_non_mapping_top_level(hass, setup, root, hass_ws_client):
    put(root, "light/list.yaml", "- a\n- b\n")
    put(root, "light/empty.yaml", "")
    result = await call(hass, hass_ws_client)
    assert result["templates"] == []
    assert {e["path"] for e in result["errors"]} == {"light/list.yaml", "light/empty.yaml"}


async def test_yaml_syntax_error(hass, setup, root, hass_ws_client):
    put(root, "light/bad.yaml", "a: [1, 2\nb: : :\n")
    put(root, "light/good.yaml", "a: 1\n")
    result = await call(hass, hass_ws_client)
    assert [t["file"] for t in result["templates"]] == ["good.yaml"]
    assert len(result["errors"]) == 1
    assert result["errors"][0]["path"] == "light/bad.yaml"
    assert result["errors"][0]["error"]


async def test_oversize_file(hass, setup, root, hass_ws_client):
    put(root, "light/big.yaml", "k: " + "x" * (64 * 1024) + "\n")
    put(root, "light/edge.yaml", "k: " + "x" * 1000 + "\n")
    result = await call(hass, hass_ws_client)
    assert [t["file"] for t in result["templates"]] == ["edge.yaml"]
    assert result["errors"] == [{"path": "light/big.yaml", "error": "file is larger than 64 KiB"}]


@pytest.mark.parametrize("tag", ["!secret my_key", "!include other.yaml", "!env_var HOME"])
async def test_special_tags_rejected(hass, setup, root, hass_ws_client, tag):
    put(root, "light/tagged.yaml", f"name: {tag}\n")
    result = await call(hass, hass_ws_client)
    assert result["templates"] == []
    assert [e["path"] for e in result["errors"]] == ["light/tagged.yaml"]


async def test_invalid_utf8(hass, setup, root, hass_ws_client):
    put(root, "light/bin.yaml", b"a: \xff\xfe\n")
    result = await call(hass, hass_ws_client)
    assert result["templates"] == []
    assert result["errors"][0]["path"] == "light/bin.yaml"


async def test_symlink_escape_skipped(hass, setup, root, hass_ws_client, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (outside / "secret.yaml").write_text("leak: 1\n", encoding="utf-8")
    (outside / "dir").mkdir()
    (outside / "dir" / "a.yaml").write_text("leak: 1\n", encoding="utf-8")
    put(root, "light/ok.yaml", "x: 1\n")
    try:
        (root / "light" / "link.yaml").symlink_to(outside / "secret.yaml")
        (root / "sensor").symlink_to(outside / "dir", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symlinks are not available on this platform")
    result = await call(hass, hass_ws_client)
    assert [(t["domain"], t["file"]) for t in result["templates"]] == [("light", "ok.yaml")]
    assert result["errors"] == []


async def test_file_limit(hass, setup, root, hass_ws_client):
    for i in range(MAX_FILES + 5):
        put(root, f"light/f{i:04d}.yaml", "x: 1\n")
    result = await call(hass, hass_ws_client)
    assert len(result["templates"]) == MAX_FILES
    assert len(result["errors"]) == 1
