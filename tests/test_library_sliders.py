"""WebSocket API, validation and storage of the saved sliders (mcu-library 1.6.0)."""

import json
import time
from pathlib import Path
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.setup import async_setup_component

from custom_components.magic_card_utils import library as lib
from custom_components.magic_card_utils import library_contract as contract
from custom_components.magic_card_utils import slider_drawings
from custom_components.magic_card_utils.const import DOMAIN
from custom_components.magic_card_utils.library_contract import (
    CMD_SLIDERS_DELETE,
    CMD_SLIDERS_GET,
    CMD_SLIDERS_LIST,
    CMD_SLIDERS_SAVE,
    CMD_SUBSCRIBE,
    MAX_SLIDERS,
    SIGNAL_LIBRARY_UPDATED,
    SLIDER_DRAWINGS_MAX_BYTES,
    SLIDER_MAX_BYTES,
    SLIDER_VALUE_KEYS,
    STORAGE_KEY_SLIDERS,
)

PKG = "custom_components.magic_card_utils"
NS = "http://www.w3.org/2000/svg"
NOW = "2026-01-01T00:00:00+00:00"


def wrap(inner: str = "", attrs: str = 'viewBox="0 0 24 24"') -> str:
    return f'<svg xmlns="{NS}" {attrs}>{inner}</svg>'


GOOD = wrap('<path d="M0 0L5 5" fill="#f00"/>')


def sized(size: int) -> str:
    """A valid drawing of exactly ``size`` bytes."""
    empty = wrap('<path d=""/>')
    return empty.replace('d=""', f'd="{"M" * (size - len(empty))}"')


def make_slider(slider_id: str | None = "wave", **extra: Any) -> dict:
    slider: dict[str, Any] = {
        "id": slider_id,
        "name": "Wave",
        "author": "Ann",
        "description": "Blue wave",
        "values": {
            "track_style": "pill",
            "track_thickness": 24.5,
            "slider_color": "entity 60%",
            "show_value": False,
            "track_shape_options": {"corners": [1, 2], "points": [{"x": 0, "y": 0}]},
            "slider_animations": [{"id": "a", "preset": "aurora"}, {"preset": "smoke", "target": "fill", "intensity": 5}],
        },
        "drawings": {
            "track": {"svg": GOOD, "colour": "slider", "fit": "repeat"},
            "handle": {"svg": GOOD, "width": 20, "height": 40},
        },
    }
    if slider_id is None:
        del slider["id"]
    slider.update(extra)
    return slider


def stored(slider_id: str, **extra: Any) -> dict:
    return {**make_slider(slider_id), "created_at": NOW, "updated_at": NOW, **extra}


def summary_of(doc: dict, parts: list[str]) -> dict:
    return {**{k: v for k, v in doc.items() if k != "drawings"}, "parts": parts}


def paths(errors) -> set[str]:
    return {e["path"] for e in errors}


def drawing_errors(svg: Any) -> set[str]:
    return paths(lib.validate_slider(make_slider(drawings={"track": {"svg": svg}, "fill": {"svg": GOOD}})))


@pytest.fixture
async def setup(hass: HomeAssistant):
    assert await async_setup_component(hass, "websocket_api", {})
    await lib.async_setup_library(hass)
    await hass.async_block_till_done()


async def cmd(client, payload: dict) -> dict:
    await client.send_json_auto_id(payload)
    return await client.receive_json()


async def save(client, slider: dict, **extra: Any) -> dict:
    return await cmd(client, {"type": CMD_SLIDERS_SAVE, "slider": slider, **extra})


# ------------------------------------------------------------------- contract


def test_contract_names_and_limits():
    assert contract.MCU_LIBRARY_CONTRACT_VERSION == "1.9.0"
    assert (CMD_SLIDERS_LIST, CMD_SLIDERS_GET, CMD_SLIDERS_SAVE, CMD_SLIDERS_DELETE) == (
        "magic_card_utils/sliders_list",
        "magic_card_utils/sliders_get",
        "magic_card_utils/sliders_save",
        "magic_card_utils/sliders_delete",
    )
    assert (MAX_SLIDERS, SLIDER_MAX_BYTES, SLIDER_DRAWINGS_MAX_BYTES) == (100, 48 * 1024, 32 * 1024)
    assert {"slider_color", "track_color", "show_value", "track_style"} <= SLIDER_VALUE_KEYS
    assert not {"drawings", "live", "stops", "snap", "tick_every", "entity", "entity_high"} & SLIDER_VALUE_KEYS


# ----------------------------------------------------------------- validation


def test_valid_slider():
    assert lib.validate_slider(make_slider()) == []
    bare = {"id": "a", "name": "A", "values": {}}
    assert lib.validate_slider(bare) == []
    assert lib.validate_slider({**bare, "values": {k: 1 for k in SLIDER_VALUE_KEYS - {"slider_animations", "parts", "layers", "severity", "range_style", "range"}}}) == []


@pytest.mark.parametrize(
    ("extra", "path"),
    [
        ({"id": "Bad Id"}, "id"),
        ({"name": " "}, "name"),
        ({"author": ""}, "author"),
        ({"description": "x" * 281}, "description"),
        ({"entity": "light.a"}, "entity"),
        ({"values": None}, "values"),
        ({"values": []}, "values"),
        ({"values": {"entity": "light.a"}}, "values"),
        ({"values": {"stops": []}}, "values"),
        ({"values": {"drawings": {}}}, "values"),
        ({"values": {"track_thickness": float("nan")}}, "values.track_thickness"),
        ({"values": {"track_thickness": float("inf")}}, "values.track_thickness"),
        ({"values": {"track_shape_options": {"points": [{"x": float("-inf")}]}}}, "values.track_shape_options"),
        ({"values": {"track_thickness": 10**400}}, "values.track_thickness"),
        ({"values": {"icon": None}}, "values.icon"),
        ({"values": {"icon": {1, 2}}}, "values.icon"),
        ({"drawings": []}, "drawings"),
        ({"drawings": None}, "drawings"),
        ({"drawings": {"thumb": {"svg": GOOD}}}, "drawings.thumb"),
        ({"drawings": {"track": GOOD}}, "drawings.track"),
        ({"drawings": {"track": {}}}, "drawings.track.svg"),
        ({"drawings": {"track": {"svg": GOOD, "colour": "own"}}}, "drawings.track.colour"),
        ({"drawings": {"track": {"svg": GOOD, "fit": "stretch"}}}, "drawings.track.fit"),
        ({"drawings": {"fill": {"svg": GOOD, "fit": "repeat"}}}, "drawings.fill.fit"),
        ({"drawings": {"track": {"svg": GOOD, "width": 20}}}, "drawings.track.width"),
        ({"drawings": {"handle": {"svg": GOOD, "width": "20"}}}, "drawings.handle.width"),
        ({"drawings": {"handle": {"svg": GOOD, "height": True}}}, "drawings.handle.height"),
        ({"drawings": {"handle": {"svg": GOOD, "height": float("nan")}}}, "drawings.handle.height"),
        ({"drawings": {"handle": {"svg": GOOD, "height": 10**400}}}, "drawings.handle.height"),
    ],
)
def test_bad_slider(extra, path):
    assert path in paths(lib.validate_slider(make_slider(**extra)))


@pytest.mark.parametrize("item", [None, [], "x", 5])
def test_slider_not_an_object(item):
    assert lib.validate_slider(item)


def test_deep_nesting_is_refused():
    for depth in (20, 900, 100_000):
        value: Any = 1
        for _ in range(depth):
            value = [value]
        assert "values.track_shape_options" in paths(
            lib.validate_slider(make_slider(values={"track_shape_options": value}))
        )
        while isinstance(value, list):  # taken apart by hand, a deep list can overflow the stack when freed
            value = value.pop()


FULL_ANIMATION = {
    "id": "a1",
    "preset": "meteor-shower",
    "target": "fill",
    "trigger": "state",
    "state": "caf\u00e9 \U0001f600",
    "color": "entity 40%",
    "duration": "4s",
    "delay": 0.5,
    "easing": "cubic-bezier(.1, -0.2 ,3,1.25)",
    "iterations": "infinite",
    "direction": "alternate-reverse",
    "intensity": 100_000,
    "strength": -100_000,
}


def animation_paths(value: Any) -> set[str]:
    return paths(lib.validate_slider(make_slider(values={"slider_animations": value})))


@pytest.mark.parametrize("count", [1, 2, 3, 4])
def test_slider_animations(count):
    assert animation_paths([FULL_ANIMATION] * count) == set()
    assert animation_paths([{"preset": "smoke"}] * count) == set()


@pytest.mark.parametrize(
    "preset",
    ["aurora", "lava-lamp", "plasma-gradient", "gradient-flow", "color-cycle-bg", "starfield", "meteor-shower"]
    + ["bokeh", "matrix-rain", "smoke", "clouds-drift", "water-ripple", "fireworks"],
)
def test_slider_animation_presets(preset):
    assert animation_paths([{"preset": preset}]) == set()


@pytest.mark.parametrize("value", [None, True, 5, "aurora", {}, {"preset": "aurora"}, [], [FULL_ANIMATION] * 5, [None], [[]], ["aurora"], [{}]])
def test_bad_slider_animations(value):
    assert animation_paths(value) == {"values.slider_animations"}


@pytest.mark.parametrize(
    "extra",
    [
        {"color": " rgb(1 2 3 / 40%) "},
        {"color": "color-mix(in srgb, var(--primary-color) 40%, transparent)"},
        {"color": "entity.rgb_color"},
        {"duration": 0},
        {"duration": 1.0},
        {"duration": " .5s "},
        {"easing": "steps( 4 , jump-none )"},
        {"iterations": 0.5},
        {"intensity": 5.0},
        {"state": ""},
        {"state": "on\n"},
        {"id": "\U0001f600" * 32},
    ],
)
def test_slider_animation_values(extra):
    assert animation_paths([{"preset": "smoke", **extra}]) == set()


@pytest.mark.parametrize(
    "extra",
    [
        {"preset": "spin"},
        {"preset": None},
        {"preset": ["smoke"]},
        {"target": "card"},
        {"target": "handle"},
        {"trigger": "tap"},
        {"trigger_entity": "light.a"},
        {"entity": "light.a"},
        {"speed": 2},
        {"id": "x" * 65},
        {"id": "\U0001f600" * 33},
        {"id": "\ud800"},
        {"id": 5},
        {"state": "{{ states('a.b') }}"},
        {"state": "{% x %}"},
        {"color": ""},
        {"color": "red\n"},
        {"color": "\u00a0red"},
        {"color": "red;} *{display:none"},
        {"color": "url(x)"},
        {"color": "light.kitchen"},
        {"color": "rgb(1,2,3"},
        {"color": ")rgb("},
        {"color": "red/*x*/"},
        {"duration": "2s\n"},
        {"duration": "\u0662s"},
        {"duration": -1},
        {"duration": True},
        {"delay": 10**400},
        {"easing": "cubic-bezier(...,0,0,1)"},
        {"easing": "ease\n"},
        {"easing": "steps(\u0664)"},
        {"iterations": 0},
        {"iterations": True},
        {"iterations": "3"},
        {"direction": "up"},
        {"intensity": True},
        {"intensity": "5"},
        {"intensity": float("nan")},
        {"intensity": float("inf")},
        {"intensity": 100_001},
        {"strength": -100_000.5},
        {"strength": {"a": [1]}},
    ],
)
def test_bad_slider_animation_values(extra):
    assert "values.slider_animations" in animation_paths([{"preset": "aurora"}, {"preset": "smoke", **extra}])


def test_long_animation_texts_are_refused_quickly():
    """The length is checked before any pattern, so a long text costs nothing."""
    start = time.monotonic()
    for key in ("color", "duration", "easing", "state"):
        for text in ("a" * 40_000, "(" * 40_000, "cubic-bezier(" + "1" * 40_000, " " * 40_000):
            assert lib._slider_animations_error([{"preset": "smoke", key: text}])
    assert time.monotonic() - start < 1


def test_lone_surrogate_is_refused():
    assert lib.validate_slider(make_slider(name="a\ud800"))
    assert lib.validate_slider(make_slider(values={"icon": "\ud800"}))
    assert drawing_errors(GOOD + "\ud800")


def test_slider_size_counts_utf8_bytes_without_server_keys():
    slider = make_slider(values={"icon": ""}, drawings={"track": {"svg": GOOD}})
    room = SLIDER_MAX_BYTES - len(json.dumps(slider, separators=(",", ":"), ensure_ascii=False))
    slider["values"]["icon"] = "\u00e9" * (room // 2) + "x" * (room % 2)
    assert lib.validate_slider(slider) == []
    assert lib.validate_slider({**slider, "created_at": NOW, "updated_at": NOW}) == []
    slider["values"]["icon"] += "x"
    assert "" in paths(lib.validate_slider(slider))


def test_drawings_size_is_counted_together():
    half = sized(SLIDER_DRAWINGS_MAX_BYTES // 2)
    assert lib.validate_slider(make_slider(drawings={"track": {"svg": half}, "fill": {"svg": half}})) == []
    over = make_slider(drawings={"track": {"svg": half}, "fill": {"svg": half + " "}})
    assert "drawings" in paths(lib.validate_slider(over))


# ------------------------------------------------------------------- drawings

DEFS = (
    '<defs><linearGradient id="g"><stop offset="0" stop-color="red"/>'
    '<stop offset="100%" stop-color="rgba(0, 0, 0, .5)"/></linearGradient>'
    '<clipPath id="c"><circle cx="5" cy="5" r="5"/></clipPath>'
    '<mask id="m"><rect width="9" height="9" fill="white"/></mask></defs>'
)


@pytest.mark.parametrize(
    "svg",
    [
        GOOD,
        wrap(DEFS + '<rect width="9" fill="url(#g)" clip-path="url(#c)" mask="url(#m)"/>'),
        f"\n<svg xmlns='{NS}'\n  viewBox = '0,0 24 24'>\n <g>\n<path d='M0 0' ></path></g >\n</svg>\n",
        wrap('<path d="M0 0"/>', 'width="24" height="24px" viewBox="0 0 24 24"'),
        wrap('<path d="M0 0" fill="var(--mc-image-main, #fff)"/>'),
        wrap('<linearGradient id="curl"/><path d="M0 0" fill="url(#curl)"/>'),
        wrap(f'<g xmlns="{NS}"/>'),
        wrap('<clipPath id="c"><rect/></clipPath><g mask="url(#m)"><mask id="m"><rect/></mask></g>'),
        wrap("<g>" * 64 + '<path d="M0 0"/>' + "</g>" * 64),
        wrap('<clipPath id="c"/><clipPath id="d"><rect/></clipPath><clipPath id="e"><rect></rect></clipPath>'),
        wrap('<mask id="m">' + "<g/>" * 32 + "</mask>" + '<path mask="url(#m)"/>' * 8),
        wrap('<mask id="m">' + "<g/>" * 256 + '</mask><path mask="url(#m)"/>'),
        wrap('<mask id="m">' + "<g/>" * 2500 + "</mask>"),
        wrap('<mask id="m"><rect/></mask>' + '<path mask="url(#m)"/>' * 4 + '<path clip-path="url(#m)"/>' * 4),
        f'<svg xmlns="{NS}" viewBox="0 0 1 1"/>',
        *(wrap("", f'viewBox="{v}"') for v in (" 0,0,24,24 ", "0 , 0\n24\t24", "-1.5 +.5 1e2 2.5E-1")),
    ],
)
def test_drawing_accepted(svg):
    assert drawing_errors(svg) == set()


MAGNIFIED = json.loads((Path(__file__).parent / "fixtures" / "slider-drawings-magnified.json").read_text("utf-8"))


@pytest.mark.parametrize(("svg", "accepted"), [pytest.param(svg, ok, id=name) for name, svg, ok in MAGNIFIED])
def test_magnified_drawing(svg, accepted):
    """The same cases as in Magic Card: a line much larger than the picture takes a browser seconds to minutes."""
    assert drawing_errors(svg) == (set() if accepted else {"drawings.track.svg"})


UNSAFE = [
    "<script>alert(1)</script>",
    "<ScRiPt>alert(1)</ScRiPt>",
    '<script href="#a"/>',
    "<svg:script>alert(1)</svg:script>",
    f'<x:script xmlns:x="{NS}">alert(1)</x:script>',
    "<scr\x00ipt>alert(1)</scr\x00ipt>",
    "< script>alert(1)</script>",
    '<path d="M0 0" onload="alert(1)"/>',
    '<path d="M0 0" OnLoad="alert(1)"/>',
    '<path d="M0 0" onload\n=\n"alert(1)"/>',
    '<path/onload="alert(1)"/>',
    '<path d="M0 0" on\x01load="alert(1)"/>',
    '<path d="M0 0" onload=alert(1) />',
    "<foreignObject><p>x</p></foreignObject>",
    "<foreignobject/>",
    '<!ENTITY a "b">',
    '<!DOCTYPE svg [<!ENTITY a "b">]>',
    "<!DOCTYPE svg>",
    "<![CDATA[<script>]]>",
    "<!-- a -->",
    '<?xml version="1.0"?>',
    '<?xml-stylesheet href="https://example.org/a.css"?>',
    '<a href="https://example.org"><path d="M0 0"/></a>',
    '<image href="https://example.org/a.png"/>',
    '<image href="data:image/png;base64,AA"/>',
    '<use href="#a"/>',
    '<use xlink:href="https://example.org/a.svg#b"/>',
    '<linearGradient href="https://example.org/a.svg#b"/>',
    '<path d="M0 0" fill="url(https://example.org/a#b)"/>',
    '<path d="M0 0" fill="UrL(https://example.org/a#b)"/>',
    '<path d="M0 0" fill="url(//example.org/a#b)"/>',
    '<path d="M0 0" fill="url(a.svg#b)"/>',
    '<path d="M0 0" fill="url(#a) url(/b)"/>',
    '<path d="M0 0" fill="url(\n/b#c)"/>',
    "<path d=\"M0 0\" fill=\"url('https://example.org/a')\"/>",
    '<path d="M0 0" fill="&#x75;rl(/a#b)"/>',
    '<path d="M0 0" fill="&#117;rl(/a#b)"/>',
    '<path d="M0 0" fill="\\75rl(/a#b)"/>',
    '<path d="M0 0" fill="u/**/rl(/a#b)"/>',
    '<path d="M0 0" mask="url(/a.svg#b)"/>',
    "<path d=\"M0 0\" mask='src(\"/a.svg\")'/>",
    '<path d="M0 0" fill="&a;"/>',
    '<path d="M0 0" id="javascript:alert"/>',
    "<style>path{fill:red}</style>",
    '<style>@import "https://example.org/a.css";</style>',
    '<path d="M0 0" fill="@import"/>',
    '<path d="M0 0" style="fill:red"/>',
    '<path d="M0 0" class="a"/>',
    '<path d="M0 0"><animate attributeName="d" to="M1 1"/></path>',
    '<set attributeName="fill" to="red"/>',
    "<text>a</text>",
    "<title>a</title>",
    "a",
    "\u00a0",
    '<g xmlns="http://www.w3.org/1999/xhtml"/>',
    '<g xml:base="https://example.org/"/>',
    '<path d="M0 0" d="M1 1"/>',
    '<path d="\u0661"/>',
    '<g><path d="M0 0"></g></path>',
    # Each dash is drawn on its own, and a mask again for every use: a small file could hold the page for minutes.
    '<g fill="none" stroke="red" stroke-dasharray=".1">' + '<path d="M0 0H9e4V9"/>' * 1200 + "</g>",
    '<path d="M0 0" stroke-dashoffset="1"/>',
    "<g>" * 65 + '<path d="M0 0"/>' + "</g>" * 65,
    '<mask id="m"><rect/></mask>' + '<path mask="url(#m)"/>' * 5 + '<path clip-path="url(#m)"/>' * 4,
    # Two detailed shapes in one clip path can hang the browser.
    '<clipPath id="c"><rect/><rect/></clipPath>',
    '<clipPath id="c"><g><rect/></g></clipPath>',
    '<clipPath id="c"><clipPath/><rect/></clipPath>',
    '<clipPath id="c"><clipPath><rect/></clipPath></clipPath>',
    '<mask id="m">' + "<g/>" * 33 + "</mask>" + '<path mask="url(#m)"/>' * 8,
    '<mask id="m">' + "<g/>" * 257 + '</mask><path mask="url(#m)"/>',
    '<mask id="a"><rect mask="url(#b)"/></mask>',
    '<mask id="a" mask="url(#b)"><rect/></mask>',
    '<mask id="a"><g><g><rect clip-path="url(#b)"/></g></g></mask>',
    '<clipPath id="a"><rect clip-path="url(#b)"/></clipPath>',
    '<mask id="a" clip-path="url(#b)"/>',
]


@pytest.mark.parametrize("inner", UNSAFE)
def test_unsafe_drawing_refused(inner):
    assert drawing_errors(wrap(inner)) == {"drawings.track.svg"}
    assert drawing_errors(inner + GOOD) == {"drawings.track.svg"}


@pytest.mark.parametrize(
    "svg",
    [
        "",
        "hello",
        "<div/>",
        "<svg/>",
        5,
        None,
        {},
        [GOOD],
        GOOD + GOOD,
        GOOD + "x",
        GOOD + "\u00a0",
        GOOD.replace("</svg>", ""),
        GOOD.replace("/>", ">"),
        GOOD.replace(f' xmlns="{NS}"', ""),
        GOOD.replace(NS, "http://www.w3.org/1999/xhtml"),
        wrap("", 'width="24" height="24"'),
        *(
            wrap("", f'viewBox="0 0 9 9" {a}')
            for a in (
                'onload="alert(1)"',
                'fill="url(//example.org/a#b)"',
                'style="width:1px"',
                'xmlns:a="https://example.org"',
            )
        ),
        *(
            wrap("", f'viewBox="{v}"')
            for v in (
                "0,,0 24 24", ",0 0 24 24", "0 0 24 24,", "0 0 0x18 24", "0 0 1_0 24", "0 0 1e999 24",
                "0 0 1e40 24", "0 0 1e-60 24", "0 0 24. 24", "0 0 24 24 24", "0 0 24", "0 0 -24 24",
                "0 0 24 0", "0 0 24px 24", "0 0 NaN 24", "0 0 Infinity 24", "",
            )
        ),
    ],
)
def test_malformed_drawing_refused(svg):
    assert "drawings.track.svg" in drawing_errors(svg)


def test_hostile_drawings_stay_quick():
    def fill(text: str, size: int = SLIDER_DRAWINGS_MAX_BYTES - 400) -> str:
        return text * (size // len(text))

    texts = [
        fill("<svg "), fill("<g>"), fill(" "), fill("<"), fill("&a;"),
        f"<svg{fill(' a="b"')}", f"<svg{fill(' a=')}", f"<svg{fill(chr(10))}x", f"<svg {fill('a')}",
        f'<svg x="{fill("url(#")}"/>', f'<svg fill="{fill("url(#a")}"/>', f"<svg a='{fill(chr(34))}",
        wrap("", f'viewBox="{fill(" ")}x"'), wrap("", f'viewBox="{fill(", ")}"'), wrap("", f'viewBox="0 0 {fill("9")} 1"'),
        wrap(fill('<g mask="url(#a)">')),
    ]
    start = time.perf_counter()
    for text in texts:
        found = paths(lib.validate_slider(make_slider(drawings={"track": {"svg": text}})))
        assert found & {"drawings.track.svg", ""}  # "": escaped in JSON, some texts make the slider too large
    assert time.perf_counter() - start < 2
    huge = make_slider(drawings={"track": {"svg": "<svg " * 800_000}})
    assert paths(lib.validate_slider(huge)) == {""}
    assert time.perf_counter() - start < 3


# ------------------------------------------------------------------ websocket


async def test_round_trip(hass, setup, hass_ws_client, hass_storage):
    client = await hass_ws_client(hass)
    assert (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"] == {"sliders": []}

    slider = make_slider(name="  Wave ")
    doc = (await save(client, slider))["result"]["slider"]
    assert doc["created_at"] == doc["updated_at"]
    assert doc == {**make_slider(), "created_at": doc["created_at"], "updated_at": doc["updated_at"]}

    res = await cmd(client, {"type": CMD_SLIDERS_LIST})
    assert res["result"] == {"sliders": [summary_of(doc, ["track", "handle"])]}
    assert "svg" not in json.dumps(res["result"])

    res = await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ["wave", "ghost", "wave"]})
    assert res["result"] == {"sliders": [doc]}
    await hass.async_block_till_done()
    assert hass_storage[STORAGE_KEY_SLIDERS]["data"] == {"sliders": {"wave": doc}}

    assert (await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "wave"}))["result"] == {}
    assert (await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "wave"}))["success"]
    assert (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"] == {"sliders": []}
    res = await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "../x"})
    assert res["error"]["code"] == "invalid_format"


async def test_id_is_made_when_missing(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    ids = set()
    for _ in range(2):
        doc = (await save(client, make_slider(None)))["result"]["slider"]
        assert contract.LIBRARY_ID_RE.fullmatch(doc["id"])
        ids.add(doc["id"])
    assert len(ids) == 2
    res = await save(client, {**make_slider(), "id": None})
    assert res["error"]["code"] == "invalid_format"


async def test_without_drawings_and_handle_size_held(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    for slider in (make_slider("a", drawings={}), {"id": "b", "name": "B", "values": {}}):
        doc = (await save(client, slider))["result"]["slider"]
        assert "drawings" not in doc
    sliders = (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"]["sliders"]
    assert [s["parts"] for s in sliders] == [[], []]
    drawings = {"handle": {"svg": GOOD, "width": 2, "height": 500}, "track": {"svg": GOOD}}
    doc = (await save(client, make_slider("c", drawings=drawings)))["result"]["slider"]
    assert doc["drawings"]["handle"] == {"svg": GOOD, "width": 8, "height": 96}
    sliders = (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"]["sliders"]
    assert sliders[-1]["parts"] == ["track", "handle"]


async def test_get_limits(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    for ids in ([], ["x"] * 101, "x", [5]):
        assert (await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ids}))["error"]["code"] == "invalid_format"
    assert (await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ["x"] * 100}))["success"]


@pytest.mark.parametrize(
    ("extra", "path"),
    [
        ({"values": {"icon": "x" * SLIDER_MAX_BYTES}}, ""),
        ({"drawings": {"track": {"svg": sized(SLIDER_DRAWINGS_MAX_BYTES + 1)}}}, "drawings"),
        ({"values": {"entity": "light.a"}}, "values"),
        ({"drawings": {"track": {"svg": wrap("<script/>")}}}, "drawings.track.svg"),
    ],
)
async def test_invalid_save_has_field_errors(hass, setup, hass_ws_client, extra, path):
    client = await hass_ws_client(hass)
    res = await save(client, make_slider(**extra))
    assert res["error"]["code"] == "invalid_format"
    assert path in paths(res["error"]["errors"])
    assert (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"] == {"sliders": []}


async def test_library_full(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    library = hass.data[lib.DATA_LIBRARY]
    library.sliders.update({f"s{i}": stored(f"s{i}") for i in range(MAX_SLIDERS - 1)})
    assert (await save(client, make_slider("last")))["success"]
    for slider in (make_slider("more"), make_slider(None)):
        res = await save(client, slider)
        assert res["error"]["code"] == "library_full"
        assert "100 sliders" in res["error"]["message"]
    assert len(library.sliders) == MAX_SLIDERS
    assert (await save(client, make_slider("last", name="Again")))["success"]


async def test_conflict_keeps_the_stored_slider(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    first = (await save(client, make_slider()))["result"]["slider"]
    second = (await save(client, make_slider(name="Two"), base_updated_at=first["updated_at"]))["result"]["slider"]
    assert second["created_at"] == first["created_at"] and second["updated_at"] > first["updated_at"]
    res = await save(client, make_slider(name="Three"), base_updated_at=first["updated_at"])
    assert res["error"]["code"] == "conflict"
    for missing in (make_slider("ghost"), make_slider(None)):
        assert (await save(client, missing, base_updated_at=NOW))["error"]["code"] == "conflict"
    res = await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ["wave"]})
    assert res["result"]["sliders"] == [second]


async def test_save_failure_rolls_back(hass, setup, hass_ws_client, monkeypatch):
    client = await hass_ws_client(hass)
    first = (await save(client, make_slider()))["result"]["slider"]
    library = hass.data[lib.DATA_LIBRARY]
    monkeypatch.setattr(library.slider_store, "async_save", AsyncMock(side_effect=OSError("disk full")))
    assert (await save(client, make_slider(name="Two")))["error"]["code"] == "save_failed"
    assert (await save(client, make_slider("new")))["error"]["code"] == "save_failed"
    res = await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "wave"})
    assert res["error"]["code"] == "save_failed"
    assert library.sliders == {"wave": first}


async def test_events_carry_a_summary(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    assert (await cmd(client, {"type": CMD_SUBSCRIBE}))["success"]
    writer = await hass_ws_client(hass)
    doc = (await save(writer, make_slider()))["result"]["slider"]
    event = (await client.receive_json())["event"]
    assert event == {"action": "saved", "kind": "sliders", "slider": summary_of(doc, ["track", "handle"])}
    await cmd(writer, {"type": CMD_SLIDERS_DELETE, "slider_id": "wave"})
    assert (await client.receive_json())["event"] == {"action": "deleted", "kind": "sliders", "id": "wave"}


async def test_read_only_user_reads_but_cannot_write(hass, setup, hass_ws_client, hass_read_only_access_token):
    doc = (await save(await hass_ws_client(hass), make_slider()))["result"]["slider"]
    client = await hass_ws_client(hass, hass_read_only_access_token)
    assert len((await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"]["sliders"]) == 1
    assert (await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ["wave"]}))["result"]["sliders"] == [doc]
    assert (await save(client, make_slider(name="No")))["error"]["code"] == "unauthorized"
    res = await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "wave"})
    assert res["error"]["code"] == "unauthorized"
    assert hass.data[lib.DATA_LIBRARY].sliders == {"wave": doc}


async def test_not_loaded(hass, setup, hass_ws_client):
    hass.data.pop(lib.DATA_LIBRARY)
    client = await hass_ws_client(hass)
    for payload in (
        {"type": CMD_SLIDERS_LIST},
        {"type": CMD_SLIDERS_GET, "ids": ["x"]},
        {"type": CMD_SLIDERS_SAVE, "slider": make_slider()},
        {"type": CMD_SLIDERS_DELETE, "slider_id": "x"},
    ):
        assert (await cmd(client, payload))["error"]["code"] == "not_loaded", payload


# -------------------------------------------------------------- storage / unload


async def test_load_drops_broken_entries(hass, hass_storage, caplog):
    hass_storage[STORAGE_KEY_SLIDERS] = {
        "version": 1,
        "key": STORAGE_KEY_SLIDERS,
        "data": {
            "sliders": {
                "good": stored("good"),
                "drawings": stored("drawings", drawings="none"),
                "key": stored("key", values={"entity": "light.a"}),
                "mismatch": stored("other"),
                "no_dates": make_slider("no_dates"),
                "junk": 5,
            }
        },
    }
    await lib.async_setup_library(hass)
    assert hass.data[lib.DATA_LIBRARY].sliders == {"good": stored("good")}
    for key in ("drawings", "key", "mismatch", "no_dates", "junk"):
        assert f"Dropping invalid stored slider '{key}'" in caplog.text


REFUSED_DRAWINGS = {
    "magnified": {"track": {"svg": wrap('<path transform="scale(40000)" stroke="red" d="M0 0C9 0 0 9 5 5"/>')}, "fill": {"svg": GOOD}},
    "too large together": {"track": {"svg": sized(SLIDER_DRAWINGS_MAX_BYTES)}, "handle": {"svg": GOOD}},
    "another setting": {"track": {"svg": GOOD, "blur": 1}, "glow": {"svg": GOOD}},
    "no text": {"handle": {"svg": 5}, "fill": None},
}


@pytest.mark.parametrize("drawings", [pytest.param(d, id=name) for name, d in REFUSED_DRAWINGS.items()])
async def test_a_stored_slider_with_a_refused_drawing_is_never_lost(hass, hass_storage, hass_ws_client, caplog, drawings):
    """A check that became stricter must not take a slider away: not on load, and not with the next save."""
    old = stored("old", name="Old", drawings=drawings)
    hass_storage[STORAGE_KEY_SLIDERS] = {"version": 1, "key": STORAGE_KEY_SLIDERS, "data": {"sliders": {"old": old}}}
    assert await async_setup_component(hass, "websocket_api", {})
    await lib.async_setup_library(hass)
    client = await hass_ws_client(hass)
    assert (await save(client, make_slider("new")))["success"]
    assert hass_storage[STORAGE_KEY_SLIDERS]["data"]["sliders"]["old"] == old
    hass.data.pop(lib.DATA_LIBRARY)
    await lib.async_setup_library(hass)
    assert hass.data[lib.DATA_LIBRARY].sliders["old"] == old
    assert "Dropping" not in caplog.text
    assert "drawing of the stored slider 'old'" in caplog.text

    listed = (await cmd(client, {"type": CMD_SLIDERS_LIST}))["result"]["sliders"]
    assert [s["id"] for s in listed] == ["old", "new"]
    assert listed[0] == summary_of(old, [p for p in ("track", "fill", "handle") if p in drawings])
    assert (await cmd(client, {"type": CMD_SLIDERS_GET, "ids": ["old"]}))["result"]["sliders"] == [old]
    renamed = {k: v for k, v in old.items() if k not in ("created_at", "updated_at")} | {"name": "Other"}
    res = await save(client, renamed, base_updated_at=NOW)
    assert res["error"]["code"] == "invalid_format"
    assert all(path.startswith("drawings") for path in paths(res["error"]["errors"]))
    assert hass.data[lib.DATA_LIBRARY].sliders["old"] == old
    del renamed["drawings"]
    assert (await save(client, renamed, base_updated_at=NOW))["result"]["slider"]["name"] == "Other"
    assert (await cmd(client, {"type": CMD_SLIDERS_DELETE, "slider_id": "old"}))["success"]
    assert list(hass_storage[STORAGE_KEY_SLIDERS]["data"]["sliders"]) == ["new"]


async def test_load_keeps_at_most_the_cap(hass, hass_storage):
    hass_storage[STORAGE_KEY_SLIDERS] = {
        "version": 1,
        "key": STORAGE_KEY_SLIDERS,
        "data": {"sliders": {f"s{i}": stored(f"s{i}") for i in range(MAX_SLIDERS + 2)}},
    }
    await lib.async_setup_library(hass)
    assert len(hass.data[lib.DATA_LIBRARY].sliders) == MAX_SLIDERS


def library_listeners(hass: HomeAssistant) -> int:
    return len(hass.data.get("dispatcher", {}).get(SIGNAL_LIBRARY_UPDATED, {}))


async def test_subscription_ends_with_unsubscribe_and_with_the_connection(hass, setup, hass_ws_client):
    client = await hass_ws_client(hass)
    sub_id = (await cmd(client, {"type": CMD_SUBSCRIBE}))["id"]
    assert library_listeners(hass) == 1
    assert (await cmd(client, {"type": "unsubscribe_events", "subscription": sub_id}))["success"]
    assert library_listeners(hass) == 0
    await cmd(client, {"type": CMD_SUBSCRIBE})
    assert library_listeners(hass) == 1
    await client.close()
    await hass.async_block_till_done()
    assert library_listeners(hass) == 0


async def test_unload_removes_the_listeners(hass, caplog):
    assert await async_setup_component(hass, "websocket_api", {})
    hass.config.components.update({"frontend", "panel_custom", "http"})
    hass.http = MagicMock(async_register_static_paths=AsyncMock())
    entry = MockConfigEntry(domain=DOMAIN, data={"show_side_panel": True})
    entry.add_to_hass(hass)
    with (
        patch(f"{PKG}.add_extra_js_url"),
        patch(f"{PKG}.panel_custom.async_register_panel", AsyncMock()),
        patch(f"{PKG}.frontend.async_remove_panel"),
    ):
        before = dict(hass.bus.async_listeners())
        for _ in range(2):
            assert await hass.config_entries.async_setup(entry.entry_id)
            await hass.async_block_till_done()
            library = hass.data[lib.DATA_LIBRARY]
            await library.async_save("sliders", make_slider())
            assert await hass.config_entries.async_unload(entry.entry_id)
            assert entry.state is ConfigEntryState.NOT_LOADED
            assert dict(hass.bus.async_listeners()) == before
            assert library_listeners(hass) == 0
    assert "Error" not in caplog.text


def test_too_large_ends_the_check(monkeypatch):
    def never(*_args):
        raise AssertionError("checked after the slider was known to be too large")

    monkeypatch.setattr(lib, "drawings_errors", never)
    monkeypatch.setattr(lib, "_slider_value_error", never)
    big = make_slider(values={"icon": "x" * SLIDER_MAX_BYTES}, extra=1)
    assert paths(lib.validate_slider(big)) == {""}


def test_too_large_drawings_end_the_check(monkeypatch):
    monkeypatch.setattr(slider_drawings, "svg_error", lambda _svg: pytest.fail("read a text that is too large"))
    many = {f"no_{i}": 1 for i in range(5)}
    track = {"svg": "x" * (SLIDER_DRAWINGS_MAX_BYTES + 1), **many}
    assert [path for path, _ in slider_drawings.drawings_errors({"track": track, **many})] == ["drawings"]
