"""Saved icons, shapes, theme presets, sliders and designs for Magic Card: storage, validation and WebSocket API.

Implements mcu-library 1.6.0, see library_contract.py. The frontend
provider (T6) is not part of this module. Magic Card sanitises every SVG again before
use; the checks here are defence in depth and size/shape limits.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timezone
import json
import logging
import math
import re
from typing import Any
import uuid

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import (
    async_dispatcher_connect,
    async_dispatcher_send,
)
from homeassistant.helpers.storage import Store

from .const import DOMAIN
from .library_contract import (
    ATTR_DENY_RE,
    CMD_ICONS_DELETE,
    CMD_ICONS_GET,
    CMD_ICONS_LIST,
    CMD_ICONS_SAVE,
    CMD_SHAPES_DELETE,
    CMD_SHAPES_LIST,
    CMD_SHAPES_SAVE,
    CMD_DESIGNS_DELETE,
    CMD_DESIGNS_GET,
    CMD_DESIGNS_LIST,
    CMD_DESIGNS_SAVE,
    CMD_SLIDERS_DELETE,
    CMD_SLIDERS_GET,
    CMD_SLIDERS_LIST,
    CMD_SLIDERS_SAVE,
    CMD_SUBSCRIBE,
    CMD_THEME_PRESETS_DELETE,
    CMD_THEME_PRESETS_LIST,
    CMD_THEME_PRESETS_SAVE,
    AUTHOR_MAX_CHARS,
    DESCRIPTION_MAX_CHARS,
    DRAWING_HANDLE_MAX_PX,
    DRAWING_HANDLE_MIN_PX,
    DRAWING_PARTS,
    ERR_CONFLICT,
    ERR_INVALID_FORMAT,
    ERR_LIBRARY_FULL,
    ERR_NOT_LOADED,
    ERR_SAVE_FAILED,
    ICON_MAX_BYTES,
    LIBRARY_ID_RE,
    MAX_GET_IDS,
    MAX_ICONS,
    MAX_KEYWORDS,
    MAX_NAME_LENGTH,
    MAX_SHAPE_POINTS,
    MAX_SHAPES,
    BUTTON_FEEDBACK_SECONDS,
    BUTTON_STATE_KEYS,
    BUTTON_STATES,
    DESIGN_ENTITY_KEY_RE,
    DESIGN_MAX_BYTES,
    DESIGN_VALUE_KEYS,
    MAX_DESIGNS,
    MAX_SLIDERS,
    MAX_THEME_PRESETS,
    PATH_RE,
    SHAPE_KEYS,
    SHAPE_MAX_BYTES,
    SIGNAL_LIBRARY_UPDATED,
    SLIDER_ANIMATION_AMOUNT_MAX,
    SLIDER_ANIMATION_PRESETS,
    SLIDER_ANIMATION_TEXT_CHARS,
    SLIDER_ANIMATIONS_MAX,
    BACKGROUND_EFFECT_PARTS,
    BACKGROUND_KEYS,
    BORDER_SIDES,
    BORDER_STYLES,
    COMMON_KEYS,
    EFFECT_LIMITS,
    GRADIENT_STOPS,
    GRADIENT_TYPES,
    KIND_KEYS,
    LAYER_EFFECT_KEYS,
    LAYER_LOOK_KEYS,
    LOOK_MODES,
    LOOKS_MAX,
    PART_KINDS,
    SHADOWS_MAX,
    EFFECTS_MAX,
    FILL_EFFECT_PARTS,
    FILL_EFFECTS,
    PLAY_MODES,
    LAYER_ANIMATIONS,
    LAYER_ID_RE,
    LAYER_KIND_LIMITS,
    LAYER_LIMITS,
    LAYER_SHOWS,
    LAYER_STATE_MAX_CHARS,
    LAYER_STATES_MAX,
    LAYER_SVG_MAX_BYTES,
    LAYER_TEXT_MAX_CHARS,
    LAYERS_SVG_MAX_BYTES,
    MAX_LAYERS,
    PART_FONT_MAX_CHARS,
    PART_LIMITS,
    PART_NAMES,
    PART_SHADOWS,
    SLIDER_MAX_BYTES,
    SLIDER_VALUE_KEYS,
    SLIDER_VALUE_MAX_DEPTH,
    STORAGE_KEY_ICONS,
    STORAGE_KEY_SHAPES,
    STORAGE_KEY_DESIGNS,
    STORAGE_KEY_SLIDERS,
    STORAGE_KEY_THEME_PRESETS,
    STORAGE_VERSION,
    SVG_ELEMENTS,
    TEXT_DENY,
    THEME_MODES,
    THEME_PRESET_MAX_BYTES,
    THEME_VALUE_MAX_CHARS,
    THEME_VAR_RE,
    IconSummary,
    Kind,
    SliderSummary,
)
from .slider_drawings import drawings_errors, is_finite

_LOGGER = logging.getLogger(__name__)

DATA_LIBRARY = f"{DOMAIN}_library"

KEYWORD_MAX_LENGTH = 32
ICON_INPUT_KEYS = frozenset(
    {
        "id", "name", "author", "description", "keywords", "svg", "path", "secondary_path",
        "view_box",
    }
)
SHAPE_INPUT_KEYS = frozenset({"id", "name", "author", "description", "shape"})
PRESET_INPUT_KEYS = frozenset({"id", "name", "author", "description", "doc"})
SLIDER_INPUT_KEYS = frozenset({"id", "name", "author", "description", "values", "drawings"})
DESIGN_INPUT_KEYS = frozenset({"id", "name", "module", "author", "description", "values"})
# A client may echo a SavedIcon back; the server owns these two, so they are ignored.
SERVER_KEYS = frozenset({"created_at", "updated_at"})

_ELEMENT_RE = re.compile(r"<\s*([A-Za-z][\w:.-]*)")
# ATTR_DENY_RE needs whitespace before the name; browsers also split attributes on "/"
# and quotes, so this wider form closes the `<svg/onload=...>` gap.
_ATTR_DENY_WIDE_RE = re.compile(
    r"[\s/\"'](on[a-z]+|style|href|xlink:href)\s*=", re.IGNORECASE
)
_URL_RE = re.compile(r"url\(", re.IGNORECASE)
_LOCAL_URL_RE = re.compile(r"url\(#", re.IGNORECASE)

Errors = list[dict[str, str]]


def _err(path: str, message: str) -> dict[str, str]:
    return {"path": path, "message": message}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json_size(value: Any) -> int | None:
    """UTF-8 size of the compact JSON of ``value``, or None when it cannot be serialised."""
    try:
        text = json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
        return len(text.encode("utf-8"))
    except (TypeError, ValueError, RecursionError):  # a lone surrogate is a ValueError
        return None


# ------------------------------------------------------------------ validation


def _validate_common(item: dict, errors: Errors) -> None:
    item_id = item.get("id")
    if not isinstance(item_id, str) or not LIBRARY_ID_RE.fullmatch(item_id):
        errors.append(
            _err("id", "Use 1-64 lowercase letters, digits, '_' or '-', starting with a letter or digit")
        )
    name = item.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(_err("name", "A name is required"))
    elif len(name.strip()) > MAX_NAME_LENGTH:
        errors.append(_err("name", f"At most {MAX_NAME_LENGTH} characters"))
    _validate_text(item, "author", AUTHOR_MAX_CHARS, errors)
    _validate_text(item, "description", DESCRIPTION_MAX_CHARS, errors)


def _validate_text(item: dict, key: str, limit: int, errors: Errors) -> None:
    """Optional free text: a str of 1..limit characters after strip."""
    if key not in item:
        return
    value = item[key]
    if not isinstance(value, str) or not value.strip():
        errors.append(_err(key, "Must be some text, or left out"))
    elif len(value.strip()) > limit:
        errors.append(_err(key, f"At most {limit} characters"))


def _validate_keywords(keywords: Any, errors: Errors) -> None:
    if not isinstance(keywords, list):
        errors.append(_err("keywords", "Must be a list of words"))
    elif len(keywords) > MAX_KEYWORDS:
        errors.append(_err("keywords", f"At most {MAX_KEYWORDS} keywords"))
    elif not all(
        isinstance(k, str) and 1 <= len(k) <= KEYWORD_MAX_LENGTH for k in keywords
    ):
        errors.append(_err("keywords", f"Each keyword is 1-{KEYWORD_MAX_LENGTH} characters"))


def _svg_error(svg: Any) -> str | None:
    if not isinstance(svg, str):
        return "Must be SVG markup"
    if len(svg.encode("utf-8")) > ICON_MAX_BYTES:
        return f"Too large (at most {ICON_MAX_BYTES} bytes)"
    if not svg.strip().lower().startswith("<svg"):
        return "Must start with <svg"
    for element in _ELEMENT_RE.findall(svg):
        if element.lower() not in SVG_ELEMENTS:
            return f"The element <{element}> is not allowed"
    if ATTR_DENY_RE.search(svg) or _ATTR_DENY_WIDE_RE.search(svg):
        return "Event, style and link attributes are not allowed"
    lowered = svg.lower()
    for text in TEXT_DENY:
        if text in lowered:
            return f"{text!r} is not allowed"
    if len(_URL_RE.findall(svg)) != len(_LOCAL_URL_RE.findall(svg)):
        return "url() may only point to an id in the same icon"
    return None


def _path_error(path: Any) -> str | None:
    if not isinstance(path, str) or not PATH_RE.match(path):
        return "Must be SVG path data"
    if len(path.encode("utf-8")) > ICON_MAX_BYTES:
        return f"Too large (at most {ICON_MAX_BYTES} bytes)"
    return None


def _view_box_error(view_box: Any) -> str | None:
    if not isinstance(view_box, str):
        return "Must be four numbers: x y width height"
    parts = view_box.replace(",", " ").split()
    if len(parts) != 4:
        return "Must be four numbers: x y width height"
    try:
        numbers = [float(p) for p in parts]
    except ValueError:
        return "Must be four numbers: x y width height"
    if not all(math.isfinite(n) for n in numbers):
        return "Must be four finite numbers"
    if numbers[2] <= 0 or numbers[3] <= 0:
        return "Width and height must be above 0"
    return None


def validate_icon(icon: Any) -> Errors:
    """Check a SavedIconInput; returns ``{path, message}`` errors (empty when valid)."""
    if not isinstance(icon, dict):
        return [_err("", "The icon must be an object")]
    errors: Errors = []
    _validate_common(icon, errors)
    if "keywords" in icon:
        _validate_keywords(icon["keywords"], errors)
    for key in icon:
        if key not in ICON_INPUT_KEYS and key not in SERVER_KEYS:
            errors.append(_err(str(key), "Unknown field"))
    message = _svg_error(icon.get("svg"))
    if message:
        errors.append(_err("svg", message))
    message = _path_error(icon.get("path"))
    if message:
        errors.append(_err("path", message))
    if "secondary_path" in icon:
        message = _path_error(icon["secondary_path"])
        if message:
            errors.append(_err("secondary_path", message))
    message = _view_box_error(icon.get("view_box"))
    if message:
        errors.append(_err("view_box", message))
    return errors


def validate_shape(item: Any) -> Errors:
    """Check a SavedShapeInput; returns ``{path, message}`` errors (empty when valid)."""
    if not isinstance(item, dict):
        return [_err("", "The shape must be an object")]
    errors: Errors = []
    _validate_common(item, errors)
    for key in item:
        if key not in SHAPE_INPUT_KEYS and key not in SERVER_KEYS:
            errors.append(_err(str(key), "Unknown field"))

    shape = item.get("shape")
    if not isinstance(shape, dict):
        errors.append(_err("shape", "Must be an object"))
        return errors
    size = _json_size(shape)
    if size is None:
        errors.append(_err("shape", "Is not valid JSON"))
        return errors
    if size > SHAPE_MAX_BYTES:
        errors.append(_err("shape", f"Too large ({size} bytes, at most {SHAPE_MAX_BYTES})"))
    unknown = sorted(str(k) for k in shape if k not in SHAPE_KEYS)
    if unknown:
        errors.append(_err("shape", "Unknown option: " + ", ".join(unknown)))
    if "points" in shape:
        points = shape["points"]
        if not isinstance(points, list) or not all(isinstance(p, dict) for p in points):
            errors.append(_err("shape.points", "Must be a list of points"))
        elif len(points) > MAX_SHAPE_POINTS:
            errors.append(_err("shape.points", f"At most {MAX_SHAPE_POINTS} points"))
    return errors


def _theme_value_ok(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, str):
        return len(value) <= THEME_VALUE_MAX_CHARS
    if isinstance(value, (int, float)):
        return math.isfinite(value)
    return False


def _theme_vars_error(variables: Any, allow_modes: bool) -> str | None:
    if not isinstance(variables, dict):
        return "Must be an object"
    for key, value in variables.items():
        if allow_modes and key == "modes":
            continue
        if not isinstance(key, str) or not THEME_VAR_RE.fullmatch(key):
            return f"{str(key)[:40]!r} is not a valid variable name"
        if not _theme_value_ok(value):
            return (
                f"The value of {key} must be text (at most {THEME_VALUE_MAX_CHARS} "
                "characters) or a number"
            )
    return None


def _theme_doc_error(doc: Any) -> str | None:
    """Rules of revision 3. External urls and card-mod-* keys are accepted on purpose."""
    message = _theme_vars_error(doc, True)
    if message:
        return message
    if "modes" in doc:
        modes = doc["modes"]
        if not isinstance(modes, dict):
            return "modes must be an object"
        for mode, variables in modes.items():
            if mode not in THEME_MODES:
                return "modes may only contain light and dark"
            message = _theme_vars_error(variables, False)
            if message:
                return f"modes.{mode}: {message}"
    size = _json_size(doc)
    if size is None:
        return "Is not valid JSON"
    if size > THEME_PRESET_MAX_BYTES:
        return f"Too large ({size} bytes, at most {THEME_PRESET_MAX_BYTES})"
    return None


def validate_theme_preset(item: Any) -> Errors:
    """Check a SavedThemePresetInput; returns ``{path, message}`` errors (empty when valid)."""
    if not isinstance(item, dict):
        return [_err("", "The theme preset must be an object")]
    errors: Errors = []
    _validate_common(item, errors)
    for key in item:
        if key not in PRESET_INPUT_KEYS and key not in SERVER_KEYS:
            errors.append(_err(str(key), "Unknown field"))
    message = _theme_doc_error(item.get("doc"))
    if message:
        errors.append(_err("doc", message))
    return errors


def _slider_value_error(value: Any, depth: int = SLIDER_VALUE_MAX_DEPTH) -> str | None:
    if isinstance(value, (str, bool)):
        return None
    if isinstance(value, (int, float)):
        return None if is_finite(value) else "Must be a finite number"
    if not isinstance(value, (list, dict)):
        return "Must be text, a number, true or false, a list or an object"
    if depth <= 0:
        return "Is nested too deeply"
    for item in value.values() if isinstance(value, dict) else value:
        message = _slider_value_error(item, depth - 1)
        if message:
            return message
    return None


# The checks of one background animation take exactly what Magic Card takes (src/look-editor/slider/saved-values.ts).
# Every text is at most SLIDER_ANIMATION_TEXT_CHARS long before a pattern sees it, and patterns match the whole text.
_PRINTABLE_RE = re.compile(r"[ -~]*")
_TEMPLATE_RE = re.compile(r"\{[{%#]")
_TIME_RE = re.compile(r"(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:m?s)?")
_NUMBER = r" *-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+) *"
_EASING_RE = re.compile(
    r"linear|ease|ease-in|ease-out|ease-in-out|spring|smooth|snap"
    rf"|cubic-bezier\({_NUMBER}(?:,{_NUMBER}){{3}}\)"
    r"|steps\( *[0-9]+ *(?:, *(?:start|end|jump-(?:start|end|none|both)) *)?\)"
)
_ENTITY_COLOUR_RE = re.compile(r"entity(?:\.[a-z0-9_]{1,64})?(?: +[0-9]+(?:\.[0-9]+)?%)?")
_ENTITY_ID_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z0-9_]")
_COLOUR_RE = re.compile(r"[#A-Za-z0-9_ (),.%+*/-]+")
_COLOUR_FUNCTION_RE = re.compile(r"([A-Za-z-]+) *\(")
_COLOUR_FUNCTIONS = frozenset(
    {
        "rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch", "color", "color-mix", "var",
        "light-dark", "calc", "min", "max", "clamp",
    }
)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and is_finite(value)


def _is_free_text(value: Any) -> bool:
    return isinstance(value, str) and not _TEMPLATE_RE.search(value) and not any("\ud800" <= c <= "\udfff" for c in value)


def _is_ascii(value: Any) -> bool:
    return isinstance(value, str) and bool(_PRINTABLE_RE.fullmatch(value))


def _is_colour(value: Any) -> bool:
    if not _is_ascii(value):
        return False
    text = value.strip(" ")
    if _ENTITY_COLOUR_RE.fullmatch(text):
        return True
    if not _COLOUR_RE.fullmatch(text) or _ENTITY_ID_RE.search(text) or "/*" in text or "*/" in text:
        return False
    depth = 0
    for char in text:
        depth += (char == "(") - (char == ")")
        if depth < 0:
            return False
    names = _COLOUR_FUNCTION_RE.findall(text)
    return depth == 0 and len(names) == text.count("(") and all(n.lower() in _COLOUR_FUNCTIONS for n in names)


def _is_time(value: Any) -> bool:
    if _is_number(value):
        return value >= 0
    return _is_ascii(value) and bool(_TIME_RE.fullmatch(value.strip(" ")))


def _is_amount(value: Any) -> bool:
    return _is_number(value) and -SLIDER_ANIMATION_AMOUNT_MAX <= value <= SLIDER_ANIMATION_AMOUNT_MAX


def _one_of(*words: str) -> Callable[[Any], bool]:
    return lambda value: isinstance(value, str) and value in words


_ANIMATION_CHECKS: dict[str, Callable[[Any], bool]] = {
    "id": _is_free_text,
    "preset": _one_of(*SLIDER_ANIMATION_PRESETS),
    "target": _one_of("track", "fill"),
    "trigger": _one_of("always", "entity_on", "state"),
    "state": _is_free_text,
    "color": _is_colour,
    "duration": _is_time,
    "delay": _is_time,
    "easing": lambda value: isinstance(value, str) and bool(_EASING_RE.fullmatch(value)),
    "iterations": lambda value: value == "infinite" or (_is_number(value) and value > 0),
    "direction": _one_of("normal", "reverse", "alternate", "alternate-reverse"),
    "intensity": _is_amount,
    "strength": _is_amount,
    # trigger says always and on; `play` only what it cannot
    "play": lambda value: _is_play_when(value) and value["mode"] in ("above", "below", "change"),
}


def _too_long(text: str) -> bool:
    """Longer than SLIDER_ANIMATION_TEXT_CHARS in UTF-16 units."""
    limit = SLIDER_ANIMATION_TEXT_CHARS
    return len(text) > limit or len(text) + sum(c > "\uffff" for c in text) > limit


def _slider_animations_error(value: Any) -> str | None:
    """Why this is no list of background animations of a slider, or None when every entry is usable."""
    if not isinstance(value, list):
        return "Must be a list"
    if not 1 <= len(value) <= SLIDER_ANIMATIONS_MAX:
        return f"Must hold 1 to {SLIDER_ANIMATIONS_MAX} animations"
    for number, entry in enumerate(value, 1):
        if not isinstance(entry, dict):
            return f"Animation {number} must be an object"
        if "preset" not in entry:
            return f"Animation {number} has no preset"
        for key, item in entry.items():
            check = _ANIMATION_CHECKS.get(key) if isinstance(key, str) else None
            if check is None:
                return f"Animation {number}: unknown setting {str(key)[:40]}"
            if (isinstance(item, str) and _too_long(item)) or not check(item):
                return f"Animation {number}: {key} is not valid"
    return None


def _within(low: float, high: float) -> Callable[[Any], bool]:
    return lambda value: _is_number(value) and low <= value <= high


def _short_text(limit: int) -> Callable[[Any], bool]:
    """Free text of at most ``limit`` UTF-16 units."""
    return lambda value: _is_free_text(value) and len(value) + sum(c > "\uffff" for c in value) <= limit


def _is_flag(value: Any) -> bool:
    return isinstance(value, bool)


def _is_part_colour(value: Any) -> bool:
    return isinstance(value, str) and len(value) <= 256 and not value.strip(" ").startswith("entity.") and _is_colour(value)


def _is_font(value: Any) -> bool:
    return isinstance(value, str) and len(value) <= PART_FONT_MAX_CHARS and bool(_FONT_RE.fullmatch(value))


def _is_icon(value: Any) -> bool:
    return isinstance(value, str) and len(value) <= 128 and bool(_ICON_RE.fullmatch(value))


def _is_when(value: Any) -> bool:
    if not isinstance(value, dict):
        return False
    state = _short_text(LAYER_STATE_MAX_CHARS)
    for key, item in value.items():
        if key == "states":
            if not isinstance(item, list) or len(item) > LAYER_STATES_MAX or not all(map(state, item)):
                return False
        elif key not in ("above", "below") or not _is_number(item):
            return False
    return True


def _is_play_when(value: Any) -> bool:
    if not isinstance(value, dict) or value.get("mode") not in PLAY_MODES:
        return False
    if any(key != "mode" and (key != "value" or not _is_number(item)) for key, item in value.items()):
        return False
    return value["mode"] not in ("above", "below") or "value" in value


def _is_layer_svg(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) <= LAYER_SVG_MAX_BYTES
        and len(value.encode("utf-8", "surrogatepass")) <= LAYER_SVG_MAX_BYTES
        and not drawings_errors({"track": {"svg": value}})
    )


_FONT_NAME = r"""(?:[A-Za-z0-9 _-]+|"[A-Za-z0-9 _-]+"|'[A-Za-z0-9 _-]+')"""
_FONT_RE = re.compile(rf"{_FONT_NAME}(?:, *{_FONT_NAME}){{0,3}}")
_ICON_RE = re.compile(r"[A-Za-z0-9_-]+:[A-Za-z0-9_.-]+")
def _shape(checks: dict[str, Callable[[Any], bool]], needed: tuple[str, ...] = ()) -> Callable[[Any], bool]:
    """An object with these keys only, each usable, and the needed ones present."""
    return lambda value: (
        isinstance(value, dict)
        and all(key in checks and checks[key](item) for key, item in value.items())
        and all(key in value for key in needed)
    )


def _list_of(low: int, high: int, check: Callable[[Any], bool]) -> Callable[[Any], bool]:
    return lambda value: isinstance(value, list) and low <= len(value) <= high and all(map(check, value))


_LIMIT = {key: _within(*limits) for key, limits in EFFECT_LIMITS.items()}
_BORDER_SIDE = _shape({"width": _LIMIT["side_width"], "color": _is_part_colour, "style": _one_of(*BORDER_STYLES)})
_STOP = _shape({"color": _is_part_colour, "at": _LIMIT["at"]}, ("color", "at"))
_LOOK_EFFECT_CHECKS: dict[str, Callable[[Any], bool]] = {
    "gradient": _shape(
        {"type": _one_of(*GRADIENT_TYPES), "angle": _LIMIT["angle"], "stops": _list_of(*GRADIENT_STOPS, _STOP)},
        ("type", "stops"),
    ),
    "shadows": _list_of(0, SHADOWS_MAX, _shape(
        {
            "x": _LIMIT["offset"], "y": _LIMIT["offset"], "blur": _LIMIT["shadow_blur"], "spread": _LIMIT["spread"],
            "color": _is_part_colour, "inset": _is_flag,
        },
        ("x", "y", "color"),
    )),
    "text_outline": _shape({"width": _LIMIT["outline_width"], "color": _is_part_colour}, ("width", "color")),
}


def _is_condition(value: Any) -> bool:
    state = _short_text(LAYER_STATE_MAX_CHARS)
    checks = {
        "mode": _one_of(*LOOK_MODES), "value": _is_number, "to": _is_number,
        "states": _list_of(1, LAYER_STATES_MAX, state),
    }
    if not _shape(checks, ("mode",))(value):
        return False
    mode = value["mode"]
    if mode == "state":
        return "states" in value
    if mode not in ("above", "below", "between"):
        return True
    return "value" in value and (mode != "between" or "to" in value)


def _looks_error(value: Any, look_error: Callable[[dict], str | None], name: str) -> str | None:
    """Why these are no usable rules of ``looks``, or None when all of them are."""
    if not isinstance(value, list) or len(value) > LOOKS_MAX:
        return f"{name}: looks must be a list of at most {LOOKS_MAX} rules"
    for rule in value:
        if not isinstance(rule, dict) or set(rule) != {"if", "look"} or not _is_condition(rule["if"]):
            return f"{name}: a rule of looks is not valid"
        if not isinstance(rule["look"], dict) or not rule["look"]:
            return f"{name}: a rule of looks changes nothing"
        message = look_error(rule["look"])
        if message:
            return message
    return None


_PART_CHECKS: dict[str, Callable[[Any], bool]] = {
    **{key: _within(*limits) for key, limits in PART_LIMITS.items()},
    "hidden": _is_flag,
    "color": _is_part_colour,
    "font_family": _is_font,
    "background": _is_part_colour,
    "border_color": _is_part_colour,
    "shadow": _one_of(*PART_SHADOWS),
    **_LOOK_EFFECT_CHECKS,
    "corners": _list_of(4, 4, _LIMIT["corner"]),
    "border_style": _one_of(*BORDER_STYLES),
    "borders": _shape({side: _BORDER_SIDE for side in BORDER_SIDES}),
}
_LAYER_CHECKS: dict[str, Callable[[Any], bool]] = {
    **{key: _within(*limits) for key, limits in LAYER_LIMITS.items()},
    "id": lambda value: isinstance(value, str) and bool(LAYER_ID_RE.match(value)),
    "kind": _one_of(*LAYER_KIND_LIMITS),
    "name": _short_text(LAYER_TEXT_MAX_CHARS),
    "color": _is_part_colour,
    "hidden": _is_flag,
    "locked": _is_flag,
    "behind": _is_flag,
    "when": _is_when,
    "animate": _one_of(*LAYER_ANIMATIONS),
    "play": _is_play_when,
    **{key: _PART_CHECKS[key] for key in LAYER_EFFECT_KEYS},
    **_LOOK_EFFECT_CHECKS,
}
_LAYER_KIND_CHECKS: dict[str, dict[str, Callable[[Any], bool]]] = {
    "text": {"text": _short_text(LAYER_TEXT_MAX_CHARS), "show": _one_of(*LAYER_SHOWS), "font_family": _is_font},
    "icon": {"icon": _is_icon},
    "svg": {"svg": _is_layer_svg},
}
for _kind, _limits in LAYER_KIND_LIMITS.items():
    _LAYER_KIND_CHECKS[_kind].update({key: _within(*limits) for key, limits in _limits.items()})


def _settings_error(value: dict, checks: dict[str, Callable[[Any], bool]], name: str) -> str | None:
    for key, item in value.items():
        check = checks.get(key) if isinstance(key, str) else None
        if check is None:
            return f"{name}: unknown setting {str(key)[:40]}"
        if not check(item):
            return f"{name}: {key} is not valid"
    return None


_EFFECT_CHECKS: dict[str, Callable[[Any], bool]] = {
    "type": lambda value: isinstance(value, str),
    "duration": _within(*LAYER_LIMITS["duration"]),
    "color": _is_part_colour,
    "play": _is_play_when,
}


def _effect_types(module: str, part: str) -> tuple[str, ...]:
    return (
        # of the backgrounds, only the button's moves
        *(() if part == "background" and module != "button" else LAYER_ANIMATIONS),
        *(FILL_EFFECTS if part in FILL_EFFECT_PARTS.get(module, ()) else ()),
        *(SLIDER_ANIMATION_PRESETS if part in BACKGROUND_EFFECT_PARTS.get(module, ()) else ()),
    )


def _effects_error(value: Any, module: str, part: str) -> str | None:
    """Why these are no usable effects of one part, or None when all of them are."""
    if not isinstance(value, list):
        return f"{part}: effects must be a list"
    if len(value) > EFFECTS_MAX:
        return f"{part}: at most {EFFECTS_MAX} effects"
    moves = 0
    for effect in value:
        if not isinstance(effect, dict) or effect.get("type") not in _effect_types(module, part):
            return f"{part}: unknown effect"
        message = _settings_error(effect, _EFFECT_CHECKS, f"{part} effect")
        if message:
            return message
        moves += effect["type"] in LAYER_ANIMATIONS
    return f"{part}: at most one movement" if moves > 1 else None


def _look_error(look: dict, module: str, name: str, ruled: bool = False) -> str | None:
    """Why this is no usable look of one part; ``ruled`` for the look of a rule of ``looks``."""
    kind = PART_KINDS[module][name]
    common = [key for key in COMMON_KEYS if kind != "background" or key in BACKGROUND_KEYS]
    taken = (*common, *KIND_KEYS[kind])
    checks = {key: check for key, check in _PART_CHECKS.items() if key in taken}
    settings = {key: item for key, item in look.items() if key not in ("effects", "looks")}
    message = _settings_error(settings, checks, name)
    if not message and "effects" in look:
        message = _effects_error(look["effects"], module, name)
        if not message and ruled and any("play" in effect for effect in look["effects"]):
            message = f"{name}: a rule of looks times no effect"
    if not message and "looks" in look:
        if ruled or "looks" not in taken:
            return f"{name}: unknown setting looks"
        message = _looks_error(look["looks"], lambda other: _look_error(other, module, name, True), name)
    return message


def _parts_error(value: Any, module: str) -> str | None:
    """Why this is no set of changed parts of a ``module``, or None when all of it is usable."""
    if not isinstance(value, dict):
        return "Must be an object"
    for name, look in value.items():
        if name not in PART_NAMES[module]:
            return f"Unknown part: {str(name)[:40]}"
        if not isinstance(look, dict):
            return f"{name} must be an object"
        message = _look_error(look, module, name)
        if message:
            return message
    return None


def _layers_error(value: Any) -> str | None:
    """Why this is no list of layers, or None when every layer is usable."""
    if not isinstance(value, list):
        return "Must be a list"
    if len(value) > MAX_LAYERS:
        return f"Must hold at most {MAX_LAYERS} layers"
    size = 0
    for number, layer in enumerate(value, 1):
        if not isinstance(layer, dict):
            return f"Layer {number} must be an object"
        kind = layer.get("kind")
        if not _LAYER_CHECKS["kind"](kind):
            return f"Layer {number} has an unknown kind"
        checks = {**_LAYER_CHECKS, **_LAYER_KIND_CHECKS[kind]}
        if kind != "text":
            del checks["text_outline"]
        ruled = {key: check for key, check in checks.items() if key in LAYER_LOOK_KEYS}
        settings = {key: item for key, item in layer.items() if key != "looks"}
        message = _settings_error(settings, checks, f"Layer {number}")
        if not message and "looks" in layer:
            message = _looks_error(
                layer["looks"], lambda look: _settings_error(look, ruled, f"Layer {number}"), f"Layer {number}"
            )
        if message:
            return message
        size += len(layer.get("svg", "").encode("utf-8"))
    return f"The drawings are too large (at most {LAYERS_SVG_MAX_BYTES} bytes together)" if size > LAYERS_SVG_MAX_BYTES else None


def _slider_ranges_error(value: Any) -> str | None:
    """Colour ranges of a slider; unlike a design, a range may run to the end (no ``to``)."""
    if not isinstance(value, list) or not value:
        return "Must be a list of colour ranges"
    for item in value:
        if not isinstance(item, dict) or not {"from", "color"} <= set(item) <= {"from", "to", "color"}:
            return "Every range needs from and color, may have to, and nothing else"
        if not _is_number(item["from"]) or ("to" in item and not _is_number(item["to"])) or not _is_colour(item["color"]):
            return "from and to must be numbers and color must be a colour"
    return None


_SLIDER_CHECKS: dict[str, Callable[[Any], str | None]] = {
    "severity": _slider_ranges_error,
    "range_style": lambda value: None if value in ("solid", "segments", "gradient") else "Is not usable",
    "range": lambda value: None if isinstance(value, bool) else "Must be true or false",
    "range_gap": lambda value: None if _is_number(value) and value >= 0 else "Must be 0 or more",
    "min": lambda value: None if _is_number(value) else "Must be a number",
    "max": lambda value: None if _is_number(value) else "Must be a number",
    "step": lambda value: None if _is_number(value) and value > 0 else "Must be more than 0",
}


def validate_slider(item: Any) -> Errors:
    """Check a SavedSliderInput with its id; returns ``{path, message}`` errors (empty when valid)."""
    if not isinstance(item, dict):
        return [_err("", "The slider must be an object")]
    errors: Errors = []
    size = _json_size({k: v for k, v in item.items() if k not in SERVER_KEYS})
    if size is None:
        errors.append(_err("", "Is not valid JSON"))
    elif size > SLIDER_MAX_BYTES:
        return [_err("", f"Too large ({size} bytes, at most {SLIDER_MAX_BYTES})")]
    _validate_common(item, errors)
    for key in item:
        if key not in SLIDER_INPUT_KEYS and key not in SERVER_KEYS:
            errors.append(_err(str(key), "Unknown field"))
    values = item.get("values")
    if not isinstance(values, dict):
        errors.append(_err("values", "Must be an object"))
    else:
        unknown = sorted(str(k)[:40] for k in values if k not in SLIDER_VALUE_KEYS)
        if unknown:
            errors.append(_err("values", "Unknown setting: " + ", ".join(unknown[:10])))
        for key in SLIDER_VALUE_KEYS & values.keys():
            message = _slider_value_error(values[key])
            if key == "slider_animations":
                message = _slider_animations_error(values[key])
            elif key == "parts":
                message = message or _parts_error(values[key], "slider")
            elif key == "layers":
                message = message or _layers_error(values[key])
            elif key in _SLIDER_CHECKS:
                message = _SLIDER_CHECKS[key](values[key])
            if message:
                errors.append(_err(f"values.{key}", message))
    if "drawings" in item:
        errors.extend(_err(path, message) for path, message in drawings_errors(item["drawings"]))
    return errors


def _stored_slider_errors(item: Any) -> Errors:
    """Why a stored slider cannot be kept.

    A refused drawing is no reason: Magic Card leaves it out and shows the rest, and the slider would be lost for good
    with the next save.
    """
    errors = validate_slider(item)
    if not isinstance(item, dict) or not isinstance(item.get("drawings"), dict):
        return errors
    refused = [e for e in errors if e["path"].split(".")[0] == "drawings"]
    if refused:
        _LOGGER.warning(
            "A drawing of the stored slider %r is not shown (%s: %s)",
            item.get("id"),
            refused[0]["path"],
            refused[0]["message"],
        )
    return [e for e in errors if e not in refused]


def _design_text_error(value: Any) -> str | None:
    """Why this value holds something that belongs to one card: a template or an entity."""
    if isinstance(value, str):
        return "Must not hold a template" if _TEMPLATE_RE.search(value) else None
    if isinstance(value, dict):
        for key in value:
            if DESIGN_ENTITY_KEY_RE.search(key):
                return f"Must not hold an entity ({key[:40]})"
    for item in value.values() if isinstance(value, dict) else value if isinstance(value, list) else ():
        message = _design_text_error(item)
        if message:
            return message
    return None


def _states_error(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "Must be an object"
    for state, look in value.items():
        if state not in BUTTON_STATES:
            return f"Unknown state: {str(state)[:40]}"
        if not isinstance(look, dict):
            return f"{state} must be an object"
        for key, item in look.items():
            if key not in BUTTON_STATE_KEYS:
                return f"Unknown setting of {state}: {str(key)[:40]}"
            if not isinstance(item, dict if key == "design" else str):
                return f"{state}.{key} has the wrong type"
    return None


def _feedback_error(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "Must be an object"
    for key, item in value.items():
        if key == "enabled":
            if not isinstance(item, bool):
                return "enabled must be true or false"
            continue
        limits = BUTTON_FEEDBACK_SECONDS.get(key)
        if limits is None:
            return f"Unknown setting: {str(key)[:40]}"
        if not _is_number(item) or not limits[0] <= item <= limits[1]:
            return f"{key} must be a number from {limits[0]} to {limits[1]}"
    return None


def _severity_error(value: Any) -> str | None:
    if not isinstance(value, list):
        return "Must be a list"
    for item in value:
        if not isinstance(item, dict) or set(item) != {"from", "to", "color"}:
            return "Every range needs from, to and color, and nothing else"
        if not _is_number(item["from"]) or not _is_number(item["to"]) or not isinstance(item["color"], str):
            return "from and to must be numbers and color must be text"
    return None


_CSS_LENGTH_RE = re.compile(r"[0-9]{1,4}(\.[0-9]{1,2})?(px|em|rem|%)?")


def _rule(check: Callable[[Any], bool]) -> Callable[[Any], str | None]:
    return lambda value: None if check(value) else "Is not usable"


def _is_length(value: Any) -> bool:
    return isinstance(value, str) and bool(_CSS_LENGTH_RE.fullmatch(value))


def _options(checks: dict) -> Any:
    """An object of which every setting passes its own check."""
    return lambda value: isinstance(value, dict) and all(k in checks and checks[k](v) for k, v in value.items())


def _whole(low: int, high: int) -> Any:
    return lambda value: _within(low, high)(value) and float(value).is_integer()


_BAR_OPTIONS = {
    "segments": _whole(2, 40),
    "segment_gap": _within(0, 20),
    "value_position": _one_of("inside", "end", "above", "hidden"),
    "ticks": _whole(0, 40),
    "show_min_max": _is_flag,
    "zero": _within(-1e9, 1e9),
    "range_style": _one_of("solid", "segments", "gradient"),
    "shape": _one_of("line", "circle", "half", "three_quarter"),
    "size": _within(40, 600),
    "thickness": _within(2, 30),
    "cap": _one_of("round", "flat"),
    "start_angle": _within(-180, 180),
}


_BUTTON_OPTIONS = {
    "press": _one_of("shrink", "sink", "glow"),
    "second_line": _is_flag,
    "second_attribute": _short_text(LAYER_TEXT_MAX_CHARS),
    "second_text": _short_text(LAYER_TEXT_MAX_CHARS),
}


_LINE_SHAPE = {
    "length": _within(5, 100),
    "align": _one_of("start", "center", "end"),
    "dash": _within(1, 60),
    "gap": _within(1, 60),
    "round": _is_flag,
    "double": _is_flag,
}


_LIGHT_TEXT = _one_of("name", "state", "brightness", "last_changed", "last_updated", "none")


def _is_swatches(value: Any) -> bool:
    return isinstance(value, list) and 0 < len(value) <= 8 and all(
        bool(re.fullmatch(r"#[0-9a-fA-F]{6}", s)) if isinstance(s, str) else _whole(1000, 40000)(s) for s in value
    )


# `light_options` of a saved design; the effect list belongs to a card and is not part of it
_LIGHT_OPTIONS = {
    "layout": _one_of("horizontal", "vertical"),
    "controls": _one_of("rows", "tabs", "inline"),
    "collapse_off": _is_flag,
    "light_color": _is_flag,
    "primary": _LIGHT_TEXT,
    "secondary": _LIGHT_TEXT,
    "icon_shape": _one_of("none", "circle", "rounded", "square"),
    "slider_style": _one_of("thin", "thick"),
    "slider_height": _within(4, 60),
    "color_control": _one_of("picker", "hue", "saturation", "hue_saturation"),
    "swatches": _is_swatches,
    "temperature_track": _is_flag,
    "show_values": _is_flag,
    "show_icons": _is_flag,
    "power": _is_flag,
}


# the settings of bar, graphs, clock, weather, forecast, separator and light, by the rules of the card
_MODULE_CHECKS = {
    **{key: _rule(_is_flag) for key in (
        "fill", "show_points", "show_labels", "show_seconds", "animated_icons", "show_condition",
        "show_forecast", "show_precipitation", "show_wind", "show_extremes", "show_last", "temp_bar", "format_12h", "leading_zero",
        "show_brightness", "show_color_temp", "show_color", "show_effect", "compact",
    )},
    **{key: _rule(_is_part_colour) for key in ("bar_color", "bar_background", "line_color", "fill_color", "separator_color")},
    "bar_height": _rule(_is_length),
    "bar_options": _rule(_options(_BAR_OPTIONS)),
    "light_options": _rule(_options(_LIGHT_OPTIONS)),
    "button_options": _rule(_options(_BUTTON_OPTIONS)),
    "start_angle": _rule(_within(-360, 360)),
    "end_angle": _rule(_within(-360, 360)),
    "cap": _rule(_one_of("round", "flat")),
    "range_gap": _rule(_within(0, 20)),
    "minor_ticks": _rule(_whole(0, 10)),
    "value_position": _rule(_one_of("center", "below", "above", "hidden")),
    "separator_width": _rule(_is_length),
    "line_shape": _rule(_options(_LINE_SHAPE)),
    "direction": _rule(_one_of("horizontal", "vertical")),
    "separator_style": _rule(_one_of("solid", "dashed", "dotted", "none")),
    "date_format": _rule(_short_text(LAYER_TEXT_MAX_CHARS)),
    "clock_face": _rule(_one_of("digital", "analogue")),
    "marks": _rule(_one_of("none", "quarters", "hours", "minutes")),
    "numerals": _rule(_one_of("none", "quarters", "all")),
    "second_hand": _rule(_one_of("smooth", "tick")),
    "date_place": _rule(_one_of("above", "below", "start", "end")),
    "line_width": _rule(_within(0, 20)),
    "curve": _rule(_one_of("straight", "smooth", "step")),
    "line_style": _rule(_one_of("solid", "dashed", "dotted")),
    "grid_lines": _rule(_within(0, 10)),
    "lower_bound": _rule(_within(-1e9, 1e9)),
    "upper_bound": _rule(_within(-1e9, 1e9)),
    "forecast_days": _rule(_within(1, 14)),
    "num_forecasts": _rule(_within(1, 48)),
    "weather_layout": _rule(_one_of("row", "column")),
    "forecast_layout": _rule(_one_of("row", "list")),
    "item_gap": _rule(_within(0, 40)),
    "day_names": _rule(_one_of("narrow", "short", "long")),
}


_DESIGN_CHECKS = {
    **_MODULE_CHECKS,
    "states": _states_error,
    "feedback": _feedback_error,
    "severity": _severity_error,
    "layers": _layers_error,
    "design": lambda value: None if isinstance(value, dict) else "Must be an object",
}


def validate_design(item: Any) -> Errors:
    """Check a SavedDesignInput with its id; returns ``{path, message}`` errors (empty when valid)."""
    if not isinstance(item, dict):
        return [_err("", "The design must be an object")]
    errors: Errors = []
    size = _json_size({k: v for k, v in item.items() if k not in SERVER_KEYS})
    if size is None:
        return [_err("", "Is not valid JSON")]
    if size > DESIGN_MAX_BYTES:
        return [_err("", f"Too large ({size} bytes, at most {DESIGN_MAX_BYTES})")]
    _validate_common(item, errors)
    for key in item:
        if key not in DESIGN_INPUT_KEYS and key not in SERVER_KEYS:
            errors.append(_err(str(key), "Unknown field"))
    module = item.get("module")
    allowed = DESIGN_VALUE_KEYS.get(module) if isinstance(module, str) else None
    if allowed is None:
        errors.append(_err("module", "Unknown module"))
        return errors
    values = item.get("values")
    if not isinstance(values, dict):
        errors.append(_err("values", "Must be an object"))
        return errors
    unknown = sorted(str(k)[:40] for k in values if k not in allowed)
    if unknown:
        errors.append(_err("values", "Unknown setting: " + ", ".join(unknown[:10])))
    for key in sorted(allowed & values.keys()):
        value = values[key]
        check = _DESIGN_CHECKS.get(key)
        message = _slider_value_error(value) or _design_text_error(value) or (check(value) if check else None)
        if key == "parts" and not message:
            message = _parts_error(value, module)
        if message:
            errors.append(_err(f"values.{key}", message))
    return errors


# --------------------------------------------------------------------- storage


def _icon_summary(icon: dict) -> IconSummary:
    summary: IconSummary = {"id": icon["id"], "name": icon["name"], "updated_at": icon["updated_at"]}
    if "keywords" in icon:
        summary["keywords"] = list(icon["keywords"])
    return summary


def _slider_summary(slider: dict) -> SliderSummary:
    drawings = slider.get("drawings", {})
    summary = {k: v for k, v in slider.items() if k != "drawings"}
    summary["parts"] = [p for p in DRAWING_PARTS if p in drawings]
    return summary


def _plain_drawings(drawings: dict) -> dict:
    """A copy of validated drawings, with the handle size held in its range."""
    result = {part: dict(drawing) for part, drawing in drawings.items()}
    for side in ("width", "height"):
        if side in result.get("handle", {}):
            result["handle"][side] = min(DRAWING_HANDLE_MAX_PX, max(DRAWING_HANDLE_MIN_PX, result["handle"][side]))
    return result


def _stored_ok(doc: Any, key: str, errors: Errors) -> bool:
    return (
        not errors
        and doc.get("id") == key
        and isinstance(doc.get("created_at"), str)
        and isinstance(doc.get("updated_at"), str)
    )


class Library:
    """In-memory icon, shape, theme preset, slider and design library, each kind in its own Home Assistant Store."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.icon_store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY_ICONS)
        self.shape_store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY_SHAPES)
        self.theme_preset_store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY_THEME_PRESETS)
        self.slider_store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY_SLIDERS)
        self.design_store: Store = Store(hass, STORAGE_VERSION, STORAGE_KEY_DESIGNS)
        self.icons: dict[str, dict] = {}
        self.shapes: dict[str, dict] = {}
        self.theme_presets: dict[str, dict] = {}
        self.sliders: dict[str, dict] = {}
        self.designs: dict[str, dict] = {}

    async def async_load(self) -> None:
        """Load the stores; entries that no longer pass validation are dropped, except for the drawings of a slider."""
        self.icons = self._clean(
            await self.icon_store.async_load(), "icons", "icon", validate_icon, MAX_ICONS
        )
        self.shapes = self._clean(
            await self.shape_store.async_load(), "shapes", "shape", validate_shape, MAX_SHAPES
        )
        self.theme_presets = self._clean(
            await self.theme_preset_store.async_load(),
            "theme_presets",
            "theme preset",
            validate_theme_preset,
            MAX_THEME_PRESETS,
        )
        self.sliders = self._clean(
            await self.slider_store.async_load(), "sliders", "slider", _stored_slider_errors, MAX_SLIDERS
        )
        self.designs = self._clean(
            await self.design_store.async_load(), "designs", "design", validate_design, MAX_DESIGNS
        )

    @staticmethod
    def _clean(data: Any, root: str, label: str, validate, cap: int) -> dict[str, dict]:
        stored = data.get(root) if isinstance(data, dict) else None
        result: dict[str, dict] = {}
        if not isinstance(stored, dict):
            return result
        for key, doc in stored.items():
            if not isinstance(doc, dict) or not _stored_ok(doc, key, validate(doc)):
                _LOGGER.warning("Dropping invalid stored %s %r", label, key)
                continue
            if len(result) >= cap:
                _LOGGER.warning("Dropping stored %s %r: library is full", label, key)
                continue
            result[key] = doc
        return result

    def _table(self, kind: Kind) -> tuple[dict[str, dict], Store, int]:
        if kind == "icons":
            return self.icons, self.icon_store, MAX_ICONS
        if kind == "shapes":
            return self.shapes, self.shape_store, MAX_SHAPES
        if kind == "sliders":
            return self.sliders, self.slider_store, MAX_SLIDERS
        if kind == "designs":
            return self.designs, self.design_store, MAX_DESIGNS
        return self.theme_presets, self.theme_preset_store, MAX_THEME_PRESETS

    def check_save(self, kind: Kind, item_id: str, base_updated_at: str | None) -> str | None:
        """Return an error code when the save must be refused, else None."""
        table, _, cap = self._table(kind)
        existing = table.get(item_id)
        if existing is None and len(table) >= cap:
            return ERR_LIBRARY_FULL
        if base_updated_at is not None and (
            existing is None or existing["updated_at"] != base_updated_at
        ):
            return ERR_CONFLICT
        return None

    async def async_save(self, kind: Kind, item: dict) -> dict:
        """Store a validated input item and return the saved document.

        Memory is updated before the first await, so the conflict check done just
        before stays valid. A failed write restores the previous state.
        """
        table, store, _ = self._table(kind)
        item_id = item["id"]
        now = _now()
        previous = table.get(item_id)
        doc = self._build(kind, item, previous["created_at"] if previous else now, now)
        table[item_id] = doc
        try:
            await store.async_save({kind: table})
        except Exception:
            if previous is None:
                table.pop(item_id, None)
            else:
                table[item_id] = previous
            raise
        if kind == "icons":
            change: dict = {"action": "saved", "kind": kind, "icon": _icon_summary(doc)}
        elif kind == "shapes":
            change = {"action": "saved", "kind": kind, "shape": doc}
        elif kind == "sliders":
            change = {"action": "saved", "kind": kind, "slider": _slider_summary(doc)}
        elif kind == "designs":
            change = {"action": "saved", "kind": kind, "design": doc}
        else:
            change = {"action": "saved", "kind": kind, "theme_preset": doc}
        async_dispatcher_send(self.hass, SIGNAL_LIBRARY_UPDATED, change)
        return doc

    @staticmethod
    def _build(kind: Kind, item: dict, created_at: str, updated_at: str) -> dict:
        doc: dict[str, Any] = {"id": item["id"], "name": item["name"].strip()}
        for key in ("author", "description"):
            if key in item:
                doc[key] = item[key].strip()
        if kind == "icons":
            if "keywords" in item:
                doc["keywords"] = list(item["keywords"])
            doc["svg"] = item["svg"]
            doc["path"] = item["path"]
            if "secondary_path" in item:
                doc["secondary_path"] = item["secondary_path"]
            doc["view_box"] = item["view_box"]
        elif kind == "shapes":
            doc["shape"] = json.loads(json.dumps(item["shape"]))
        elif kind == "sliders":
            doc["values"] = json.loads(json.dumps(item["values"]))
            if item.get("drawings"):
                doc["drawings"] = _plain_drawings(item["drawings"])
        elif kind == "designs":
            doc["module"] = item["module"]
            doc["values"] = json.loads(json.dumps(item["values"]))
        else:
            doc["doc"] = json.loads(json.dumps(item["doc"]))
        doc["created_at"] = created_at
        doc["updated_at"] = updated_at
        return doc

    async def async_delete(self, kind: Kind, item_id: str) -> bool:
        table, store, _ = self._table(kind)
        previous = table.pop(item_id, None)
        if previous is None:
            return False
        try:
            await store.async_save({kind: table})
        except Exception:
            table[item_id] = previous
            raise
        async_dispatcher_send(
            self.hass,
            SIGNAL_LIBRARY_UPDATED,
            {"action": "deleted", "kind": kind, "id": item_id},
        )
        return True


def _get_library(hass: HomeAssistant) -> Library | None:
    return hass.data.get(DATA_LIBRARY)


def _send_invalid(
    connection: websocket_api.ActiveConnection,
    msg_id: int,
    message: str,
    errors: Errors | None = None,
) -> None:
    """Send an ``invalid_format`` error, with field errors when there are any."""
    payload = websocket_api.error_message(msg_id, ERR_INVALID_FORMAT, message)
    if errors:
        payload["error"]["errors"] = errors
    connection.send_message(payload)


def _not_loaded(connection: websocket_api.ActiveConnection, msg_id: int) -> None:
    connection.send_error(msg_id, ERR_NOT_LOADED, "The library is not loaded")


async def async_setup_library(hass: HomeAssistant) -> None:
    """Load the library (once per Home Assistant run) and register the commands."""
    if DATA_LIBRARY not in hass.data:
        library = Library(hass)
        await library.async_load()
        hass.data[DATA_LIBRARY] = library

    for command in (
        ws_icons_list,
        ws_icons_get,
        ws_icons_save,
        ws_icons_delete,
        ws_shapes_list,
        ws_shapes_save,
        ws_shapes_delete,
        ws_theme_presets_list,
        ws_theme_presets_save,
        ws_theme_presets_delete,
        ws_sliders_list,
        ws_sliders_get,
        ws_sliders_save,
        ws_sliders_delete,
        ws_designs_list,
        ws_designs_get,
        ws_designs_save,
        ws_designs_delete,
        ws_subscribe_library,
    ):
        websocket_api.async_register_command(hass, command)


# Reads are intentionally not admin only: cards render for non-admin users.
@websocket_api.websocket_command({vol.Required("type"): CMD_ICONS_LIST})
@callback
def ws_icons_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return a summary of every saved icon. Any authenticated user."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    connection.send_result(
        msg["id"], {"icons": [_icon_summary(i) for i in library.icons.values()]}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_ICONS_GET,
        vol.Required("ids"): vol.All(
            [str], vol.Length(min=1, max=MAX_GET_IDS)
        ),
    }
)
@callback
def ws_icons_get(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the full icons for the given ids; unknown ids are left out."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    icons = [library.icons[i] for i in dict.fromkeys(msg["ids"]) if i in library.icons]
    connection.send_result(msg["id"], {"icons": icons})


@websocket_api.websocket_command({vol.Required("type"): CMD_SHAPES_LIST})
@callback
def ws_shapes_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return every saved shape (shapes are small). Any authenticated user."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    connection.send_result(msg["id"], {"shapes": list(library.shapes.values())})


@websocket_api.websocket_command({vol.Required("type"): CMD_THEME_PRESETS_LIST})
@callback
def ws_theme_presets_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return every theme preset in full (at most 100). Any authenticated user."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    connection.send_result(
        msg["id"], {"theme_presets": list(library.theme_presets.values())}
    )


@websocket_api.websocket_command({vol.Required("type"): CMD_SLIDERS_LIST})
@callback
def ws_sliders_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return every saved slider without its drawings. Any authenticated user."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    connection.send_result(
        msg["id"], {"sliders": [_slider_summary(s) for s in library.sliders.values()]}
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_SLIDERS_GET,
        vol.Required("ids"): vol.All(
            [str], vol.Length(min=1, max=MAX_GET_IDS)
        ),
    }
)
@callback
def ws_sliders_get(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the full sliders for the given ids; unknown ids are left out."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    sliders = [library.sliders[i] for i in dict.fromkeys(msg["ids"]) if i in library.sliders]
    connection.send_result(msg["id"], {"sliders": sliders})


@websocket_api.websocket_command({vol.Required("type"): CMD_SUBSCRIBE})
@callback
def ws_subscribe_library(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Subscribe to library changes. No initial state; clients list first."""
    if _get_library(hass) is None:
        _not_loaded(connection, msg["id"])
        return
    sub_id = msg["id"]

    @callback
    def forward(change: dict) -> None:
        connection.send_message(websocket_api.event_message(sub_id, change))

    connection.subscriptions[sub_id] = async_dispatcher_connect(
        hass, SIGNAL_LIBRARY_UPDATED, forward
    )
    connection.send_result(sub_id)


async def _save(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
    kind: Kind,
    key: str,
    validate,
) -> None:
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    item = msg[key]
    errors = validate(item)
    if errors:
        _send_invalid(connection, msg["id"], f"The {key} is not valid", errors)
        return
    code = library.check_save(kind, item["id"], msg.get("base_updated_at"))
    if code == ERR_LIBRARY_FULL:
        limit = library._table(kind)[2]
        connection.send_error(
            msg["id"], code, f"The library is full (at most {limit} {kind})"
        )
        return
    if code == ERR_CONFLICT:
        connection.send_error(
            msg["id"], code, f"The {key} was changed elsewhere; reload and try again"
        )
        return
    try:
        doc = await library.async_save(kind, item)
    except Exception:  # noqa: BLE001 - log details, answer generically
        _LOGGER.exception("Saving %s %r failed", key, item["id"])
        connection.send_error(msg["id"], ERR_SAVE_FAILED, f"The {key} could not be saved")
        return
    connection.send_result(msg["id"], {key: doc})


async def _delete(
    hass: HomeAssistant,
    connection: websocket_api.ActiveConnection,
    msg: dict,
    kind: Kind,
    key: str,
) -> None:
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    item_id = msg[key]
    if not LIBRARY_ID_RE.fullmatch(item_id):
        _send_invalid(
            connection, msg["id"], f"Invalid {key}", [_err(key, "Invalid id")]
        )
        return
    try:
        await library.async_delete(kind, item_id)
    except Exception:  # noqa: BLE001 - log details, answer generically
        _LOGGER.exception("Deleting %s %r failed", kind, item_id)
        connection.send_error(msg["id"], ERR_SAVE_FAILED, "The item could not be deleted")
        return
    connection.send_result(msg["id"], {})


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_ICONS_SAVE,
        vol.Required("icon"): dict,
        vol.Optional("base_updated_at"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_icons_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Create or replace an icon by id. Admin only."""
    await _save(hass, connection, msg, "icons", "icon", validate_icon)


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_ICONS_DELETE,
        # "id" is the WebSocket message id, so the item id has its own key.
        vol.Required("icon_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_icons_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Delete an icon by id; deleting an unknown id succeeds. Admin only."""
    await _delete(hass, connection, msg, "icons", "icon_id")


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_SHAPES_SAVE,
        vol.Required("shape"): dict,
        vol.Optional("base_updated_at"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_shapes_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Create or replace a shape by id. Admin only."""
    await _save(hass, connection, msg, "shapes", "shape", validate_shape)


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_SHAPES_DELETE,
        vol.Required("shape_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_shapes_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Delete a shape by id; deleting an unknown id succeeds. Admin only."""
    await _delete(hass, connection, msg, "shapes", "shape_id")


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_THEME_PRESETS_SAVE,
        vol.Required("theme_preset"): dict,
        vol.Optional("base_updated_at"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_theme_presets_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Create or replace a theme preset by id. Admin only."""
    await _save(
        hass, connection, msg, "theme_presets", "theme_preset", validate_theme_preset
    )


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_THEME_PRESETS_DELETE,
        vol.Required("theme_preset_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_theme_presets_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Delete a theme preset by id; deleting an unknown id succeeds. Admin only."""
    await _delete(hass, connection, msg, "theme_presets", "theme_preset_id")


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_SLIDERS_SAVE,
        vol.Required("slider"): dict,
        vol.Optional("base_updated_at"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_sliders_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Create or replace a slider by id; without an id a new one is made. Admin only."""
    msg = {**msg, "slider": {"id": uuid.uuid4().hex, **msg["slider"]}}
    await _save(hass, connection, msg, "sliders", "slider", validate_slider)


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_SLIDERS_DELETE,
        vol.Required("slider_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_sliders_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Delete a slider by id; deleting an unknown id succeeds. Admin only."""
    await _delete(hass, connection, msg, "sliders", "slider_id")


@websocket_api.websocket_command({vol.Required("type"): CMD_DESIGNS_LIST})
@callback
def ws_designs_list(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return every saved design of a button or a gauge. Any authenticated user."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    connection.send_result(msg["id"], {"designs": list(library.designs.values())})


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_DESIGNS_GET,
        vol.Required("ids"): vol.All([str], vol.Length(min=1, max=MAX_GET_IDS)),
    }
)
@callback
def ws_designs_get(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Return the designs for the given ids; unknown ids are left out."""
    library = _get_library(hass)
    if library is None:
        _not_loaded(connection, msg["id"])
        return
    designs = [library.designs[i] for i in dict.fromkeys(msg["ids"]) if i in library.designs]
    connection.send_result(msg["id"], {"designs": designs})


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_DESIGNS_SAVE,
        vol.Required("design"): dict,
        vol.Optional("base_updated_at"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_designs_save(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Create or replace a design by id; without an id a new one is made. Admin only."""
    msg = {**msg, "design": {"id": uuid.uuid4().hex, **msg["design"]}}
    library = _get_library(hass)

    def validate(item: Any) -> Errors:
        errors = validate_design(item)
        if not errors and library and (old := library.designs.get(item["id"])) and old["module"] != item["module"]:
            errors.append(_err("module", "Cannot change"))
        return errors

    await _save(hass, connection, msg, "designs", "design", validate)


@websocket_api.websocket_command(
    {
        vol.Required("type"): CMD_DESIGNS_DELETE,
        vol.Required("design_id"): str,
    }
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_designs_delete(
    hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict
) -> None:
    """Delete a design by id; deleting an unknown id succeeds. Admin only."""
    await _delete(hass, connection, msg, "designs", "design_id")
