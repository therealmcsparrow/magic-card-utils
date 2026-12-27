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
_STRAIGHT = frozenset({"line", "polyline", "polygon"})
# Limits of the magic-card contract slider-drawings: elements inside one another with the root, uses of a mask,
# those uses times the elements inside all masks and clip paths, how many times larger than the smaller side of the
# viewBox a line width, and a coordinate or length of a shape that can have curves, may be after its transforms, the
# same for the sum of the numbers of a path with relative or smooth commands, whose steps add up, and for all
# elements added up, those in a mask or clip path once for every use.
MAX_DEPTH = 65
MAX_MASKED = 8
MAX_MASK_WORK = 256
MAX_REACH = 300
MAX_STEPS = 20 * MAX_REACH
MAX_REACH_WORK = 40_000
_TOO_FAR = (
    "A line is drawn far larger than the viewBox "
    f"(at most {MAX_REACH} times its smaller side, after width, position and transforms)"
)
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
_NUMBERS_RE = re.compile(r"[+-]?[0-9]*\.?[0-9]+(?:[eE][+-]?[0-9]+)?")
_PATH_RE = re.compile(r"[A-DF-Za-df-z]|" + _NUMBERS_RE.pattern)
# How many numbers one step of a path command has, where it is not two.
_STEP_NUMBERS = {"a": 7, "c": 6, "s": 4, "q": 4, "h": 1, "v": 1}
# Units in units of the drawing; any other one counts as an inch, the longest.
_UNITS = {"px": 1, "mm": 96 / 25.4, "cm": 96 / 2.54, "pt": 96 / 72, "pc": 16}
_TRANSFORM_RE = re.compile(r"([A-Za-z]{1,9})[ \t\r\n]*+\(([0-9 \t\r\n.,eE+-]*+)\)")
_SIZE_RE = re.compile(r"d|points|[cr]?[xy]|[xy][12]|r|width|height|stroke-width")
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


def _sides(value: str) -> tuple[float, float] | None:
    """The smaller and the larger side of a viewBox, or None when it is not valid."""
    numbers = [_single(n) for n in _NUMBER_GAP_RE.split(value.strip(" \t\r\n"), maxsplit=4)]
    if len(numbers) != 4 or not all(map(math.isfinite, numbers)) or numbers[2] <= 0 or numbers[3] <= 0:
        return None
    return min(numbers[2:]), max(numbers[2:])


def _numbers(value: str) -> list[float]:
    return [float(n) for n in _NUMBERS_RE.findall(value)]


def _long(x: float, y: float) -> float:
    # math.hypot may give another last bit than the check in Magic Card
    return math.sqrt(x * x + y * y)


def _stretch(transform: str) -> float:
    """The most a transform lengthens a line; infinity for one that is not understood."""
    if re.search(r"[^ \t\r\n,]", _TRANSFORM_RE.sub("", transform)):
        return math.inf
    most = 1.0
    for name, arguments in _TRANSFORM_RE.findall(transform):
        n = _numbers(arguments)
        if name == "matrix" and len(n) == 6:
            a, b, c, d = n[:4]
            most *= (_long(a + d, b - c) + _long(a - d, b + c)) / 2
        elif name == "scale" and len(n) in (1, 2):
            most *= max(map(abs, n))
        elif name in ("skewX", "skewY") and n and abs(n[0]) < 90:
            most *= 90 / (90 - abs(n[0]))  # never below the true value, which needs a tangent
        elif name not in ("translate", "rotate"):
            return math.inf
    return most


def _path_reach(path: str) -> float:
    """An upper bound of the largest number of a path.

    An arc with radii that are too small for its two ends is enlarged until it reaches both, so a flat one gets far
    larger than its numbers. The steps of relative and smooth commands add up.
    """
    x = y = start_x = start_y = most = total = 0.0
    command = ""
    numbers: list[float] = []
    pos = 0
    while match := _PATH_RE.search(path, pos):
        token = match.group()
        pos = match.end()
        if token.isalpha():
            command = token
            numbers = []
            if token in "Zz":
                x, y = start_x, start_y
            continue
        kind = command.lower()
        if kind == "a" and len(numbers) in (3, 4) and token[0] in "01":
            # a flag is one character, and the next number may follow at once
            token = token[0]
            pos = match.start() + 1
        n = float(token)
        most = max(most, abs(n))
        total += abs(n)
        numbers.append(n)
        if len(numbers) < _STEP_NUMBERS.get(kind, 2):
            continue
        from_x, from_y = x, y
        if command == kind:
            x = x + n if kind == "h" else x if kind == "v" else x + numbers[-2]
            y = y + n if kind == "v" else y if kind == "h" else y + n
        else:
            x = n if kind == "h" else x if kind == "v" else numbers[-2]
            y = n if kind == "v" else y if kind == "h" else n
        if kind == "m":
            start_x, start_y = x, y
        if kind == "a":
            small, large = sorted(map(abs, numbers[:2]))
            if small > 0:
                most = max(most, large * max(1.0, _long(x - from_x, y - from_y) / 2 / small))
        numbers = []
    if re.search("[a-yT]", path):
        most = max(most, total * MAX_REACH / MAX_STEPS)
    return most


def _reach(name: str, value: str, side: float) -> float:
    """An upper bound of the largest number of an attribute in units of the drawing with this larger side."""
    if name == "d":
        return _path_reach(value)
    most = max((abs(n) for n in _numbers(value)), default=0.0)
    if name == "points":
        return most
    if "(" in value:
        return most * math.inf
    if "%" in value:
        return most * (side / 100)
    unit = _NUMBERS_RE.sub("", value).strip(" \t\r\n").lower()
    return most * _UNITS.get(unit, 96) if re.search("[a-z]", unit) else most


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
    path has one element: two detailed ones can hang the browser. A mask takes the scale of the element that uses it, and
    a line width that of the element that inherits it, so both are compared with the limit at the end.
    """
    names: list[str] = []
    masking = 0
    masked = 0
    inside = 0
    clipped = False
    scales: list[float] = []
    side = larger = 0.0
    in_mask = 0.0
    elements = 0
    work = mask_work = 0.0
    line = top_scale = use_scale = 1.0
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
            scales.pop()
            masking -= name in _MASKING
        else:
            if name not in ELEMENTS:
                return f"The element <{name[:40]}> is not allowed"
            attributes = _attributes(attribute_text)
            if isinstance(attributes, str):
                return attributes
            if first:
                sides = _sides(attributes.get("viewBox", ""))
                if name != "svg" or "xmlns" not in attributes or not sides:
                    return "Must start with an <svg> that has xmlns and a viewBox with a width and height above 0"
                side, larger = sides
            elif name == "svg":
                return "An <svg> inside the drawing is not allowed"
            own = _stretch(attributes.get("transform", ""))
            scale = max(1.0, own) if name in _MASKING else own * (scales[-1] if scales else 1.0)
            if not scale < math.inf:
                return "A transform is not valid or enlarges too much"
            reach = 0.0
            # a browser cuts a shape without curves off at the picture, so its position costs nothing
            straight = name in _STRAIGHT or (name == "rect" and not attributes.keys() & {"rx", "ry"})
            for key, value in attributes.items():
                if key in ("maskContentUnits", "clipPathUnits") and value.startswith("o"):
                    return f"{key} must be userSpaceOnUse"
                # Magic Card leaves out the size of the root, and a gradient has no line
                if not _SIZE_RE.fullmatch(key) or (first and key[0] in "whxy") or "Gradient" in name:
                    continue
                n = _reach(key, value, larger)
                if straight and key != "stroke-width":
                    if not n < math.inf:
                        return "A number is too large"
                    continue
                if not n * scale <= MAX_REACH * side:
                    return _TOO_FAR
                if key == "stroke-width":
                    line = max(line, n)
                else:
                    reach = max(reach, n * scale)
            top_scale = max(top_scale, scale)
            clip = "clipPath" in names
            if clip and clipped:
                return "A clip path may hold only one shape"
            clipped = clip
            if masking:
                inside += 1
                in_mask = max(in_mask, reach)
                mask_work += reach
            elements += 1
            work += reach
            uses = ("mask" in attributes) + ("clip-path" in attributes)
            if uses and (masking or name in _MASKING):
                return "A mask or clip path may not use another"
            if uses:
                masked += uses
                use_scale = max(use_scale, scale)
            if masked > MAX_MASKED:
                return f"Too many uses of a mask or clip path (at most {MAX_MASKED})"
            if not empty:
                if len(names) >= MAX_DEPTH:
                    return f"Too many elements inside one another (at most {MAX_DEPTH})"
                names.append(name)
                scales.append(scale)
                masking += name in _MASKING
        if not names:
            thick = line * top_scale
            if max(in_mask, thick) * use_scale > MAX_REACH * side:
                return _TOO_FAR
            work += (mask_work * masked + (elements + inside * masked) * thick) * use_scale
            if work > MAX_REACH_WORK * side:
                return "Too many shapes are drawn far larger than the viewBox"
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
