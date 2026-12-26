"""Check of the drawings of a saved slider: SVG text for the track, the fill and the handle.

A drawing is later shown as a picture or a mask, so only plain shapes are taken: known elements and attributes in
their exact case, quoted plain values and nothing between the tags. The text is read once from start to end with
possessive patterns; no XML parser is involved, so no entity is expanded and nothing is loaded. The rules are those of
magic-card src/slider-look/drawings.ts: what the card shows is accepted here.
"""

from __future__ import annotations

import math
import re
import struct
from typing import Any

from .library_contract import DRAWING_PARTS, SLIDER_DRAWINGS_MAX_BYTES

SVG_NS = "http://www.w3.org/2000/svg"
ELEMENTS = frozenset(
    "svg g path circle ellipse rect line polyline polygon defs linearGradient radialGradient stop clipPath mask".split()
)
ATTRIBUTES = frozenset(
    (
        "d cx cy r rx ry x y x1 y1 x2 y2 fx fy fr width height points fill stroke stroke-width stroke-linecap "
        "stroke-linejoin stroke-miterlimit opacity fill-opacity stroke-opacity "
        "transform viewBox id offset stop-color stop-opacity gradientUnits gradientTransform spreadMethod clip-path "
        "clipPathUnits mask maskUnits maskContentUnits fill-rule clip-rule paint-order vector-effect visibility "
        "preserveAspectRatio"
    ).split()
)
_MASKING = frozenset({"mask", "clipPath"})
# Limits of the magic-card contract slider-drawings: elements inside one another with the root, uses of a mask,
# and those uses times the elements inside all masks and clip paths.
MAX_DEPTH = 65
MAX_MASKED = 32
MAX_MASK_WORK = 2048
_PART_KEYS = {
    "track": frozenset({"svg", "colour", "fit"}),
    "fill": frozenset({"svg", "colour"}),
    "handle": frozenset({"svg", "colour", "width", "height"}),
}

# One tag, with the white space before it: closing slash, name, attributes, empty-element slash.
_TAG_RE = re.compile(
    r"""[ \t\r\n]*+<(/?)([A-Za-z]++)"""
    r"""((?:[ \t\r\n]++[A-Za-z][A-Za-z0-9_-]*+[ \t\r\n]*+=[ \t\r\n]*+(?:"[^"<]*+"|'[^'<]*+'))*+)"""
    r"""[ \t\r\n]*+(/?)>"""
)
_ATTR_RE = re.compile(r"""([A-Za-z][A-Za-z0-9_-]*+)[ \t\r\n]*+=[ \t\r\n]*+("[^"]*+"|'[^']*+')""")
_END_RE = re.compile(r"[ \t\r\n]*+")
# No colon, backslash, ampersand, quote, at sign or control character: no address, escape or character reference.
_VALUE_RE = re.compile(r"[A-Za-z0-9_ .,%/#()+\t\r\n-]*+")
_URL_RE = re.compile(r"url\(", re.IGNORECASE)
_LOCAL_URL_RE = re.compile(r"url\(#[A-Za-z][A-Za-z0-9_.-]*+\)", re.IGNORECASE)
_NUMBER_RE = re.compile(r"[+-]?(?:[0-9]++(?:\.[0-9]++)?|\.[0-9]++)(?:[eE][+-]?[0-9]++)?")
_NUMBER_GAP_RE = re.compile(r"[ \t\r\n]++(?:,[ \t\r\n]*+)?|,[ \t\r\n]*+")


def is_finite(value: float) -> bool:
    """Like math.isfinite, with False for an integer too large for a float."""
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _single(text: str) -> float:
    """A number in the single precision a browser keeps, or NaN when it is not a finite plain number."""
    if not _NUMBER_RE.fullmatch(text):
        return math.nan
    try:
        return struct.unpack("f", struct.pack("f", float(text)))[0]
    except OverflowError:
        return math.nan


def _view_box_ok(value: str) -> bool:
    numbers = [_single(n) for n in _NUMBER_GAP_RE.split(value.strip(" \t\r\n"), maxsplit=4)]
    return len(numbers) == 4 and all(map(math.isfinite, numbers)) and numbers[2] > 0 and numbers[3] > 0


def _attributes(text: str) -> dict[str, str] | str:
    """The attributes of a start tag, or a message for the first one refused."""
    found: dict[str, str] = {}
    for name, quoted in _ATTR_RE.findall(text):
        value = quoted[1:-1]
        if name in found:
            return f"The attribute {name[:40]!r} is repeated"
        if name == "xmlns":
            if value != SVG_NS:
                return f"xmlns must be {SVG_NS}"
        elif name not in ATTRIBUTES:
            return f"The attribute {name[:40]!r} is not allowed"
        elif not _VALUE_RE.fullmatch(value) or _URL_RE.search(_LOCAL_URL_RE.sub("", value)):
            return f"The value of {name} is not allowed"
        found[name] = value
    return found


def svg_error(svg: str) -> str | None:
    """A message for the first thing refused, or None for one plain drawing. The caller has checked the size.

    A mask or clip path may not use another: the browser draws the inner one again for every use, so a short text
    could take minutes. The limits on nesting and on uses of a mask, and leaving out dashes, have the same reason. A clip
    path has one element: two detailed ones can hang the browser.
    """
    names: list[str] = []
    masking = 0
    masked = 0
    inside = 0
    clipped = False
    pos = 0
    while True:
        first = pos == 0
        match = _TAG_RE.match(svg, pos)
        if not match:
            return "Must be one <svg> with only shapes: no text, comments, declarations or unquoted values"
        pos = match.end()
        closing, name, attribute_text, empty = match.groups()
        if closing:
            if attribute_text or empty or not names or names.pop() != name:
                return f"The closing tag </{name[:40]}> does not match"
            masking -= name in _MASKING
        else:
            if name not in ELEMENTS:
                return f"The element <{name[:40]}> is not allowed"
            attributes = _attributes(attribute_text)
            if isinstance(attributes, str):
                return attributes
            if first and not (name == "svg" and "xmlns" in attributes and _view_box_ok(attributes.get("viewBox", ""))):
                return "Must start with an <svg> that has xmlns and a viewBox with a width and height above 0"
            clip = "clipPath" in names
            if clip and clipped:
                return "A clip path may hold only one shape"
            clipped = clip
            inside += masking > 0
            uses = ("mask" in attributes) + ("clip-path" in attributes)
            if uses and (masking or name in _MASKING):
                return "A mask or clip path may not use another"
            masked += uses
            if masked > MAX_MASKED:
                return f"Too many uses of a mask or clip path (at most {MAX_MASKED})"
            if not empty:
                if len(names) >= MAX_DEPTH:
                    return f"Too many elements inside one another (at most {MAX_DEPTH})"
                names.append(name)
                masking += name in _MASKING
        if not names:
            if masked * inside > MAX_MASK_WORK:
                return "The masks and clip paths have too many shapes for the number of times they are used"
            return None if _END_RE.fullmatch(svg, pos) else "Nothing may follow </svg>"


def drawings_errors(drawings: Any) -> list[tuple[str, str]]:
    """``(path, message)`` for everything refused in the ``drawings`` of a slider; empty when valid."""
    if not isinstance(drawings, dict):
        return [("drawings", "Must be an object")]
    texts: dict[str, str] = {}
    for part in DRAWING_PARTS:
        drawing = drawings.get(part)
        if isinstance(drawing, dict) and isinstance(drawing.get("svg"), str):
            texts[part] = drawing["svg"]
    # The length is a lower bound of the size, so a text far over the limit is neither encoded nor read.
    size = sum(map(len, texts.values()))
    if size <= SLIDER_DRAWINGS_MAX_BYTES:
        size = sum(len(t.encode("utf-8", "surrogatepass")) for t in texts.values())
    if size > SLIDER_DRAWINGS_MAX_BYTES:
        return [("drawings", f"Too large (at most {SLIDER_DRAWINGS_MAX_BYTES} bytes together)")]
    errors: list[tuple[str, str]] = []
    for part, drawing in drawings.items():
        path = f"drawings.{str(part)[:40]}"
        if part not in DRAWING_PARTS:
            errors.append((path, "Unknown part"))
            continue
        if not isinstance(drawing, dict):
            errors.append((path, "Must be an object"))
            continue
        for key, value in drawing.items():
            if key not in _PART_KEYS[part]:
                message = "Unknown field"
            elif key == "colour" and value != "slider":
                message = "Must be 'slider', or left out"
            elif key == "fit" and value != "repeat":
                message = "Must be 'repeat', or left out"
            elif key in ("width", "height") and (
                isinstance(value, bool) or not isinstance(value, (int, float)) or not is_finite(value)
            ):
                message = "Must be a number"
            else:
                continue
            errors.append((f"{path}.{str(key)[:40]}", message))
        if part not in texts:
            errors.append((f"{path}.svg", "Must be SVG markup"))
    for part, svg in texts.items():
        message = svg_error(svg)
        if message:
            errors.append((f"drawings.{part}.svg", message))
    return errors
