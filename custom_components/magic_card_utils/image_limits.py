"""What a library image may cost to draw.

An image with very many dashes, with heavy masks or clip paths, or with shapes far larger than the image can freeze the
page of everyone who opens the dashboard. The work of an image is estimated from its markup, and a save over the limit is
refused. A value the browser ignores is ignored here too. Magic Card src/svg-image/draw-limits.ts does the same sums in
the same order and must refuse the same images, so a change here is a change there. What is not known costs the most it
can: NaN stands for a scale that is lost, and an image whose work is NaN is refused.

The markup has passed images.validate_image before it comes here. Every pattern is linear.
"""

from __future__ import annotations

import html
import math
import re
from typing import Any

from . import library_images_contract as contract

# The most work of an image that may be saved. One unit is about a millisecond of drawing on a desktop computer.
_MAX_WORK = 1500
# How many times larger than the image a shape may be, and all shapes together for what each is larger.
_MAX_LARGER = 300
_MAX_LARGER_SUM = 5000
# A shape of straight lines only costs the same at any size, so up to here it counts as no larger than the image, and
# its line, as far as that is no wider than the image, counts for the sum as many times as the shape is larger. No shape
# inside the flattest image that can be saved is larger than this, and a browser fills one of this size without delay.
_MAX_STRAIGHT = 4096
# A dash, and the most a dash costs more when its line is wide.
_DASH = 0.005
_DASH_WIDE = 0.3
# One use of a mask or clip path, and what it costs more on a shape as large as the image.
_USE = 0.1
_MASK_USE = 4
_CLIP_USE = 1.4
# A use costs the full price from 1 / _SPREAD of the image.
_SPREAD = 2.5
# A masked group costs this much more, as it can get a layer of its own. That layer is as fine in both directions as in the
# finest one, so it costs even more when the square of how uneven the scale is, divided by _UNEVEN, is higher.
_LAYER = 4
_UNEVEN = 100
# A shape in a mask or clip path, each of its segments, and its outline when that is as long as the image.
_SHAPE = 0.06
_SEGMENT = 0.005
_LENGTH = 0.04
# Two segments that may cross in a clip path of more than one shape, and two cubic curves of one shape that may.
_PAIR = 0.02
_KNOT = 0.2
# Above this many shapes the browser draws a clip path as a mask and does not join the shapes.
_JOINED_SHAPES = 42
_MAX_CHECKS = 500_000
_MAX_REFERENCES_DEEP = 100
# An animation can enlarge a line by this much, and the segments in a mask or clip path until each is as long as the
# image.
_GROWN = 100
_GROWN_SEGMENT = 0.05
# Bounds beyond this are not known.
_FAR = 1e9
# A browser draws no more pixels than this for each unit of an image, whatever the size of the view box.
_PIXELS = 1000
# The longest dash and the largest letters of a browser, and what it reads as zero.
_MAX_DASH = 33554400
_MAX_FONT = 10000
_ZERO = 1e-45
_PI = 3.141592653589793
# A browser counts an arc in 32 bits and draws an angle that is nearly a quarter turn as that quarter turn. On a flat
# arc this changes the size many times over, so an arc is measured closely only where it cannot: the angle within one
# turn, no radius below 1 / _HUGE and no end point beyond _HUGE, the larger radius at most _ORDINARY times the smaller
# one, half the chord at least _SHORT of the radii, and the end points no further from the origin than _DISTANT times
# the smaller radius for each radius in half the chord. An arc that takes the long way round on a chord over _STRETCHED
# times its radii bulges by what a browser rounds, so its end points stay within _NEARBY times instead. _SPARE covers
# what rounding moves there, to a thousandth of the size of the arc. From a radius of 1 a browser may also put the
# points of an arc on whole numbers, which moves each side at most _WHOLE and makes the arc at most 10 times _WHOLE
# longer.
_ORDINARY = 4096
_NEARBY = 512
_DISTANT = 8192
_STRETCHED = 1.5
_HUGE = 2**32
_SHORT = 1 / 64
_SPARE = 1 + 1 / 32
_WHOLE = 0.5

_MESSAGES = {
    contract.REASON_TOO_MANY_DASHES: (
        "The dashed lines hold too many dashes and could freeze the page. Make the dashes longer or the lines shorter"
    ),
    contract.REASON_MASKS_TOO_HEAVY: (
        "The masks and clip paths take too long to draw and could freeze the page. Use fewer or simpler ones"
    ),
    contract.REASON_DRAWN_TOO_LARGE: (
        "Parts of the image are drawn far larger than the image itself and could freeze the page. Make them smaller"
    ),
}

# Every run is possessive: a value can be a megabyte, and a run that gives characters back could take a square of that.
_NUMBER = r"[+-]?+(?:[0-9]++(?:[.][0-9]*+)?+|[.][0-9]++)(?:[eE][+-]?+[0-9]++)?+"
_PATH_RE = re.compile(rf"[A-Za-z]|{_NUMBER}")
_NUMBERS_RE = re.compile(_NUMBER)
_NUMBER_START_RE = re.compile(r"[+-]?[.]?[0-9]")
# One item of a list with the comma before it; nothing else may stand between two items.
_ITEM_RE = re.compile(
    r"[ \t\r\n\f]*+(?:,[ \t\r\n\f]*+)?+([+-]?+(?:[0-9]++(?:[.][0-9]++)?+|[.][0-9]++)(?:[eE][+-]?+[0-9]++)?+)"
    r"(%|[a-zA-Z]++(?![a-zA-Z0-9_-]))?+[ \t\r\n\f]*+"
)
_TRANSFORM_RE = re.compile(
    r"[ \t\r\n\f]*+(?:,[ \t\r\n\f]*+)?+([a-zA-Z]++)[ \t\r\n\f]*+[(]([^()]*+)[)][ \t\r\n\f]*+"
)
_COMMA_FIRST_RE = re.compile(r"[ \t\r\n\f]*+,")
_NONE_RE = re.compile(r"none|initial", re.IGNORECASE | re.ASCII)
_SCREEN_RE = re.compile(r"(?:[sld]?v|cq)(?:w|h|i|b|min|max)")
# The largest number of a browser.
_MAX_NUMBER = 3.4e38
_UNITS = {
    "px": 1, "rem": 16, "rlh": 18, "ric": 16, "rex": 8, "rch": 8, "rcap": 11, "cm": 37.8, "mm": 3.78, "q": 0.945,
    "in": 96, "pt": 1.333, "pc": 16,
}  # fmt: skip
_FONT_UNITS = {"em": 1, "ic": 1, "lh": 1.2, "ex": 0.5, "ch": 0.5, "cap": 0.7}
_FONTS = {
    "xx-small": 9, "x-small": 10, "small": 13, "medium": 16, "initial": 16, "large": 18, "x-large": 24,
    "xx-large": 32, "xxx-large": 48,
}  # fmt: skip
_ARGUMENTS = {"matrix": (6,), "translate": (1, 2), "scale": (1, 2), "rotate": (1, 3), "skewX": (1,), "skewY": (1,)}
_COUNTS = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}

_TAG_RE = re.compile(r"""<(/?)([A-Za-z][A-Za-z0-9]*+)((?:[^>"']++|"[^"]*+"|'[^']*+')*+)>""")
_ATTRIBUTE_RE = re.compile(r"""([^ \t\n\r\f=/>"']++)[ \t\n\r\f]*+=[ \t\n\r\f]*+(?:"([^"]*+)"|'([^']*+)')""")
_TEXT_SPACE_RE = re.compile(r"[ \t\r\n]++")
_REFERENCE_RE = re.compile(r"none|url\(#([A-Za-z][A-Za-z0-9_.-]{0,63})\)")

# What String.prototype.trim removes on the card, where an attribute value is trimmed before it is checked.
JS_TRIM = (
    "\t\n\v\f\r \xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a"
    "\u2028\u2029\u202f\u205f\u3000\ufeff"
)
# The card drops a length or a transform that does not match, and then the value of the parent element counts.
_LENGTH_VALUE_RE = re.compile(rf"[{JS_TRIM}0-9.,+%a-zA-Z-]+")
_TRANSFORM_VALUE_RE = re.compile(
    rf"(?:[ ,\t\n\r]*+(?:matrix|translate|scale|rotate|skewx|skewy)\([{JS_TRIM}0-9.,eE+-]*+\)){{1,16}}[ ,\t\n\r]*+",
    re.IGNORECASE | re.ASCII,
)
# The strokes the card keeps: a hex colour, a word, a gradient, a theme colour or a colour function.
_PAINT_RE = re.compile(
    rf"#[0-9a-fA-F]{{3,8}}|[A-Za-z]{{3,20}}|{_REFERENCE_RE.pattern}"
    rf"|var\([{JS_TRIM}]*+--[a-z0-9][a-z0-9-]{{0,63}}[{JS_TRIM}]*+(?:,[{JS_TRIM}]*+#[0-9a-fA-F]{{3,8}}[{JS_TRIM}]*+)?\)"
)
_COLOUR_RE = re.compile(rf"[A-Za-z0-9_{JS_TRIM}.,%/#()+-]+")
_FUNCTION_RE = re.compile(rf"([A-Za-z-]*+)[{JS_TRIM}]*+\(")
_COLOUR_FUNCTIONS = frozenset(
    {"rgb", "rgba", "hsl", "hsla", "hwb", "lab", "lch", "oklab", "oklch", "color", "color-mix"}
)
_MAX_PAINT_CHARS = 200
_LENGTH_NAMES = frozenset(
    {
        "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2", "width", "height", "viewBox",
        "stroke-width", "stroke-dasharray", "stroke-miterlimit", "font-size",
    }
)  # fmt: skip
# The attributes that count, by their lower-case name.
_ATTRIBUTES = {
    name.lower(): name
    for name in (
        *_LENGTH_NAMES,
        *("id", "d", "points", "values", "transform", "mask", "clip-path", "maskContentUnits", "clipPathUnits"),
        *("maskUnits", "stroke"),
        *("vector-effect", "visibility"),
    )
}
_ELEMENTS = {name.lower(): name for name in (*contract.IMAGE_KEPT_ELEMENTS, contract.MORPH_ELEMENT)}
_NO_CONTENT = frozenset({"defs", "linearGradient", "radialGradient", "title"})

Matrix = tuple[float, float, float, float, float, float]
Corners = tuple[float, float, float, float]
_SAME: Matrix = (1, 0, 0, 1, 0, 0)
_LOST: Matrix = (math.nan,) * 6


class _Element:
    __slots__ = ("attributes", "children", "letters", "name")

    def __init__(self, name: str, attributes: dict[str, str]) -> None:
        self.name = name
        self.attributes = attributes
        self.children: list[_Element] = []
        self.letters = 0


class _Shape:
    """An outline, with the boxes of its segments when ``boxed``; ``curved`` when not every segment is a straight line.

    The last number of a box is 0 for a cubic curve and -1 for any other segment.
    """

    __slots__ = ("boxed", "boxes", "curved", "length", "segments")

    def __init__(self, boxed: bool, length: float = 0, segments: int = 0) -> None:
        self.boxed = boxed
        self.curved = False
        self.length = length
        self.segments = segments
        self.boxes: list[tuple[float, float, float, float, int]] = []


class _Scope:
    """The page, a mask or a clip path."""

    __slots__ = (
        "apart",
        "boxes",
        "busy",
        "fitted",
        "kind",
        "moved",
        "moving",
        "own",
        "region",
        "shapes",
        "straight",
        "sure",
        "total",
        "uses",
    )

    def __init__(self, kind: str) -> None:
        self.kind = kind
        # Work, drawn length, dashes, dashes by width, dashes of strokes that do not scale, and work by area.
        self.own: list[float] = [0, 0, 0, 0, 0, 0]
        # Kind, name, scale, whether the sides stay level, the longest side and the part of the image it covers, and how
        # many times more a mask costs.
        self.uses: list[tuple[str, str, float, bool, float, float, float]] = []
        # The content is measured in the size of the shape that uses it.
        self.fitted = False
        # The size of the region of a mask, in units of the user space or as a part of the shape.
        self.region: tuple[bool, float] = (False, 1)
        # A clip path: the segments of its shapes with the number of the shape, below zero for one that is not a cubic
        # curve, how many shapes surely count, and whether only one plain rectangle does.
        self.boxes: list[tuple[float, float, float, float, int]] = []
        self.shapes = 0
        self.sure = 0
        self.straight = False
        # The shapes that an animation moves apart from the others, their segments, and the pairs with a segment of another
        # shape.
        self.moving: set[int] = set()
        self.moved = 0
        self.apart = 0
        self.total: list[float] | None = None
        self.busy = False


def draw_errors(svg: str, animation: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """The error of a valid drawing that would take too long to draw, or none.

    With an animation parts may move, grow and get a stroke.
    """
    reason = draw_limit(svg, animation)
    return [{"path": "svg", "message": _MESSAGES[reason], "reason": reason}] if reason else []


def draw_limit(svg: str, animation: dict[str, Any] | None = None) -> str | None:
    """What makes a valid drawing too heavy to save, or None when it draws in time.

    The card parses markup as XML, where a name in another case is unknown and dropped, and falls back to HTML, where
    every case counts. Markup with such a name must pass both ways.
    """
    root, miscased = _tree(svg, any_case=False)
    reason = _limit(root, animation)
    return reason or (_limit(_tree(svg, any_case=True)[0], animation) if miscased else None)


def _limit(root: _Element | None, animation: dict[str, Any] | None) -> str | None:
    if root is None:
        return None
    dashes, masks, large = draw_work(root, animation)
    if dashes + masks <= _MAX_WORK:
        return contract.REASON_DRAWN_TOO_LARGE if large else None
    return contract.REASON_TOO_MANY_DASHES if dashes > masks else contract.REASON_MASKS_TOO_HEAVY


def _tree(svg: str, any_case: bool) -> tuple[_Element | None, bool]:
    """The elements the card keeps, and whether a name that counts is written in another case."""
    root: _Element | None = None
    miscased = False
    taken: set[str] = set()
    # The open elements by lower-case name; an element the card drops, or one inside it, is None.
    stack: list[tuple[str, _Element | None]] = []
    # How many open elements have each name, so that a stray closing tag is not searched for.
    opened: dict[str, int] = {}
    pos = 0
    for tag in _TAG_RE.finditer(svg):
        if tag.start() > pos and stack and stack[-1][1] is not None and stack[-1][1].name in ("text", "tspan"):
            stack[-1][1].letters += len(_TEXT_SPACE_RE.sub("", html.unescape(svg[pos : tag.start()])))
        pos = tag.end()
        closing, written, rest = tag.groups()
        lower = written.lower()
        if closing:
            if opened.get(lower):
                name = ""
                while name != lower:
                    name = stack.pop()[0]
                    opened[name] -= 1
            continue
        name = _ELEMENTS.get(lower, "")
        if written != name:
            miscased = True
        element: _Element | None = None
        if (any_case or written == name) and (not stack or stack[-1][1] is not None):
            attributes: dict[str, str] = {}
            for match in _ATTRIBUTE_RE.finditer(rest):
                known = _ATTRIBUTES.get(match[1].lower())
                if known is None:
                    continue
                if match[1] != known:
                    miscased = True
                    if not any_case:
                        continue
                if known not in attributes:
                    attributes[known] = html.unescape(match[2] if match[2] is not None else match[3])
            attributes = {key: kept for key, value in attributes.items() if (kept := _kept(key, value)) is not None}
            identity = attributes.get("id")
            if identity is not None:
                if identity in taken or not contract.IMAGE_ID_RE.fullmatch(identity):
                    del attributes["id"]
                taken.add(identity)
            element = _Element(name, attributes)
            if stack:
                stack[-1][1].children.append(element)
            elif root is None:
                root = element
        if not rest.endswith("/"):
            stack.append((lower, element))
            opened[lower] = opened.get(lower, 0) + 1
    return root, miscased


def _kept(name: str, value: str) -> str | None:
    """The value the card keeps for an attribute, or None when it drops it."""
    if name in ("d", "points", "values"):
        return value
    if len(value) > contract.IMAGE_MAX_VALUE_CHARS:
        return None
    if value and (ord(value[0]) <= 32 or ord(value[-1]) <= 32):
        value = value.strip(JS_TRIM)
    if name in _LENGTH_NAMES:
        return value if _LENGTH_VALUE_RE.fullmatch(value) else None
    if name == "transform":
        return value if _TRANSFORM_VALUE_RE.fullmatch(value) else None
    if name in ("mask", "clip-path"):
        return value if _REFERENCE_RE.fullmatch(value) else None
    if name == "stroke":
        return value if len(value) <= _MAX_PAINT_CHARS and _is_paint(value) else None
    return value


def _is_paint(value: str) -> bool:
    if _PAINT_RE.fullmatch(value):
        return True
    if not _COLOUR_RE.fullmatch(value) or "//" in value or "/*" in value or "(" not in value:
        return False
    return all(name.lower() in _COLOUR_FUNCTIONS for name in _FUNCTION_RE.findall(value))


def _held(x: float) -> float:
    return max(-_MAX_NUMBER, min(_MAX_NUMBER, x))


def _at_most(x: float, most: float) -> float:
    """The most when x is not a number."""
    return x if x < most else most


def _hypot(x: float, y: float) -> float:
    return math.sqrt(x * x + y * y)


def _numbers(text: str | None) -> list[float]:
    return [_held(float(m)) for m in _NUMBERS_RE.findall(text or "")]


def _items(text: str | None, pattern: re.Pattern[str]) -> list[re.Match[str]] | None:
    """The items of a list, or None when anything else is in it: the browser then ignores the whole value."""
    if not text or _COMMA_FIRST_RE.match(text):
        return None
    found = []
    end = 0
    while end < len(text):
        match = pattern.match(text, end)
        if match is None:
            return None
        found.append(match)
        end = match.end()
    return found


def _plain(text: str | None) -> list[float]:
    """The numbers of a transform or view box, or none when the browser ignores them."""
    found = []
    for match in _items(text, _ITEM_RE) or ():
        number = float(match[1])
        if match[2] or abs(number) > _MAX_NUMBER:
            return []
        found.append(_held(number))
    return found


def _lengths(text: str | None, whole: float, font: float, screen: float = 20) -> list[float] | None:
    """``whole`` is what a percentage is a part of, ``screen`` a hundredth of the screen."""
    found = []
    for match in _items(text, _ITEM_RE) or ():
        unit = (match[2] or "px").lower()
        if unit == "%":
            size = whole / 100
        elif _SCREEN_RE.fullmatch(unit):
            size = screen
        elif unit in _UNITS:
            size = _UNITS[unit]
        elif unit in _FONT_UNITS:
            size = font * _FONT_UNITS[unit]
        else:
            return None
        found.append(_held(_held(float(match[1])) * size))
    return found or None


def _length(text: str | None, whole: float, font: float) -> float | None:
    if text is None:
        return None
    found = _lengths(text, whole, font)
    return found[0] if found and len(found) == 1 else None


def _turn(degrees: float) -> tuple[float, float]:
    """Sine and cosine of an angle in degrees by a fixed sum, so that every computer gives the same bits."""
    x = (math.fmod(degrees, 360) * _PI) / 180
    sin = 0.0
    cos = 0.0
    term = 1.0
    for i in range(0, 40, 2):
        cos += term
        term = (term * x) / (i + 1)
        sin += term
        term = (-term * x) / (i + 2)
    return sin, cos


def _joined(m: Matrix, t: Matrix) -> Matrix:
    """One transform after another. Above a scale of a million rounding hides what a smaller scale inside it draws."""
    if t is _SAME:
        return m
    a = m[0] * t[0] + m[2] * t[1]
    b = m[1] * t[0] + m[3] * t[1]
    c = m[0] * t[2] + m[2] * t[3]
    d = m[1] * t[2] + m[3] * t[3]
    if a * a + b * b + c * c + d * d <= 1e12:
        return a, b, c, d, m[0] * t[4] + m[2] * t[5] + m[4], m[1] * t[4] + m[3] * t[5] + m[5]
    return _LOST


def _transform_of(text: str | None) -> Matrix:
    m = _SAME
    for match in _items(text, _TRANSFORM_RE) or ():
        kind = match[1]
        v = _plain(match[2])
        if len(v) not in _ARGUMENTS.get(kind, ()):
            return _SAME
        x = v[0]
        y = v[1] if len(v) > 1 else 0
        t: Matrix
        if kind == "matrix":
            t = (v[0], v[1], v[2], v[3], v[4], v[5])
        elif kind == "translate":
            t = (1, 0, 0, 1, x, y)
        elif kind == "scale":
            t = (x, 0, 0, y if len(v) > 1 else x, 0, 0)
        else:
            # A browser rounds a large angle to another one.
            s, c = _turn(x if abs(x) <= 1e4 else math.nan)
            cy = v[2] if len(v) > 2 else 0
            tan = s / c if abs(c) > 1e-4 else math.nan
            if kind == "rotate":
                t = (c, s, -s, c, y - c * y + s * cy, cy - s * y - c * cy)
            else:
                t = (1, 0, tan, 1, 0, 0) if kind == "skewX" else (1, tan, 0, 1, 0, 0)
        m = _joined(m, t)
    return m


def _moved(m: Matrix, x0: float, y0: float, x1: float, y1: float) -> Corners:
    """The level and upright box around a box after a transform, or everything when that is not known."""
    m0, m1, m2, m3, m4, m5 = m
    a, b, c, d = m0 * x0, m0 * x1, m2 * y0, m2 * y1
    xs = (a + c + m4, b + c + m4, a + d + m4, b + d + m4)
    a, b, c, d = m1 * x0, m1 * x1, m3 * y0, m3 * y1
    ys = (a + c + m5, b + c + m5, a + d + m5, b + d + m5)
    if all(abs(v) < _FAR for v in xs + ys):
        return min(xs), min(ys), max(xs), max(ys)
    return -_FAR, -_FAR, _FAR, _FAR


def _widen(bounds: list[float], corners: Corners) -> None:
    x0, y0, x1, y1 = corners
    if x0 < bounds[0]:
        bounds[0] = x0
    if y0 < bounds[1]:
        bounds[1] = y0
    if x1 > bounds[2]:
        bounds[2] = x1
    if y1 > bounds[3]:
        bounds[3] = y1


def _view_of(w: float, h: float) -> tuple[float, float, float]:
    """What a percentage is a part of: the width, the height, and the size for everything else."""
    return w, h, _hypot(w, h) / _hypot(1, 1)


def _scale_of(m: Matrix) -> float:
    return math.sqrt(max(m[0] * m[0] + m[1] * m[1], m[2] * m[2] + m[3] * m[3]))


def _ratio(squares: float, product: float) -> float:
    """The larger of two scales divided by the smaller, from the sum of their squares and their product.

    1 when nothing is drawn.
    """
    if product == 0:
        return 1
    half = squares / abs(product) / 2
    return half + math.sqrt(max(0, half * half - 1))


def _is_straight(m: Matrix) -> bool:
    """A transform that keeps the sides of a rectangle level and upright."""
    level = abs(m[0]) + abs(m[3])
    turned = abs(m[1]) + abs(m[2])
    return turned <= 1e-9 * level or level <= 1e-9 * turned


def _add(shape: _Shape, points: list[float], length: float, room: float = 0, knot: int = -1) -> None:
    """Add one segment through the points; ``room`` is how far it may leave their box."""
    shape.length += length
    shape.segments += 1
    if not shape.boxed:
        return
    if len(points) == 4:
        x0, y0, x1, y1 = points
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        shape.boxes.append((x0 - room, y0 - room, x1 + room, y1 + room, knot))
        return
    xs = points[0::2]
    ys = points[1::2]
    shape.boxes.append((min(xs) - room, min(ys) - room, max(xs) + room, max(ys) + room, knot))


def _through(shape: _Shape, points: list[float], knot: int = -1) -> None:
    length = 0.0
    for i in range(2, len(points), 2):
        x = points[i] - points[i - 2]
        y = points[i + 1] - points[i - 1]
        length += math.sqrt(x * x + y * y)
    _add(shape, points, length, 0, knot)


def _path_shape(d: str, boxed: bool, spreads: list[list[float]] | None = None) -> _Shape:
    """The outline of a path: never shorter than the drawn one, as a curve is no longer than the line through its points.

    ``spreads`` says that the path is a frame of a change between frames that hold an arc. Between two frames a browser
    draws an arc with a chord and radii between theirs, which can be far larger than the arc of both. So each arc is
    noted there and measured roughly, with the longest chord, the largest radius and the smallest radius of all frames;
    a radius that changes its sign or is zero in only some frames counts as the smallest radius there is. A note holds
    the longest chord, the lowest and the highest of both radii as they are written, and whether a frame takes the long
    way round.
    """
    shape = _Shape(boxed)
    command = ""
    wanted = 0
    args: list[float] = []
    x = y = start_x = start_y = 0.0
    # The last control point, for the smooth curves.
    cx = cy = 0.0
    last = ""
    arcs = 0
    # How far rounding in 32 bits may have moved this point, the start of the part, and the last control point.
    drift = start_drift = lean = 0.0
    for match in _PATH_RE.finditer(d):
        token = match[0]
        count = _COUNTS.get(token.lower())
        if count is not None:
            command = token
            wanted = count
            args = []
            if count:
                continue
        else:
            if token.isalpha():
                break
            if not wanted:
                continue
            # The two flags of an arc may be written without a space after them.
            while wanted == 7 and len(args) in (3, 4) and token[:1] in ("0", "1"):
                args.append(int(token[0]))
                token = token[1:]
            if not token:
                continue
            # A path is drawn up to its first mistake.
            if len(args) in (3, 4) and wanted == 7 or not _NUMBER_START_RE.match(token):
                break
            args.append(_held(float(token)))
            if len(args) != wanted:
                continue
        kind = command.lower()
        relative = command == kind
        dx = x if relative else 0
        dy = y if relative else 0
        a = args
        args = []
        if kind == "z":
            next_x = start_x
            next_y = start_y
        else:
            next_x = x if kind == "v" else a[0 if kind == "h" else -2] + dx
            next_y = y if kind == "h" else a[-1] + dy
        # A browser rounds each point: relative steps add that up, an absolute point ends it, but the line to it runs
        # from the moved point.
        step = 2**-22 * (abs(x) + abs(y) + abs(next_x) + abs(next_y))
        loose = drift + start_drift if kind == "z" else 0 if relative else drift
        slack = step + loose
        if kind == "z":
            drift = start_drift
        elif relative or kind in ("h", "v"):
            drift += step
        else:
            drift = 0.0
        if kind == "m":
            start_drift = drift
            slack = 0
            # A fill closes the part before this one.
            if last and last != "z":
                _add(shape, [x, y, start_x, start_y], 0)
            _add(shape, [next_x, next_y, next_x, next_y], 0)
            start_x = next_x
            start_y = next_y
            command = "l" if relative else "L"
        elif kind == "a":
            # The end points may lie that much further apart than they are written, and an arc grows with that.
            chord = _hypot(next_x - x, next_y - y) + step + loose
            slack = 0
            rx = abs(a[0])
            ry = abs(a[1])
            small = min(rx, ry)
            long = a[3]
            if spreads is not None:
                if arcs == len(spreads):
                    spreads.append([chord, a[0], a[0], a[1], a[1], long])
                every = spreads[arcs]
                arcs += 1
                every[0] = chord = max(every[0], chord)
                every[1] = min(every[1], a[0])
                every[2] = max(every[2], a[0])
                every[3] = min(every[3], a[1])
                every[4] = max(every[4], a[1])
                every[5] = long = max(every[5], long)
                rx = max(-every[1], every[2])
                ry = max(-every[3], every[4])
                # A radius of zero in every frame leaves a line.
                least = min(max(every[1], -every[2]), max(every[3], -every[4]))
                small = 0 if min(rx, ry) < _ZERO else max(_ZERO, least)
            if small < _ZERO:
                _through(shape, [x, y, next_x, next_y])
            else:
                big = max(rx, ry)
                hx = (next_x - x) / 2
                hy = (next_y - y) / 2
                # Never too short, whatever the angle: the chord enlarged by the ratio of the radii.
                ratio = big / small
                around = 2 * _PI * max(rx, ry, (chord * ratio) / 2)
                rough = around if long else min((_PI / 2) * chord * ratio, around)
                s, c = _turn(a[2])
                # Half the chord measured in radii; from 1 the radii grow with it, and the arc is half an ellipse on
                # the chord.
                half = _hypot((c * hx + s * hy) / rx, (c * hy - s * hx) / ry)
                far = max(abs(x), abs(y), abs(next_x), abs(next_y))
                out = rough / 2
                furthest = (_NEARBY if long and half > _STRETCHED else _DISTANT) * small * half
                if (
                    spreads is None
                    and abs(a[2]) <= 360
                    and small * _HUGE >= 1
                    and far <= _HUGE
                    and big <= _ORDINARY * small
                    and half >= _SHORT
                    and far + loose * 2**22 <= furthest
                ):
                    # A short arc stays in the ellipse on its chord, a long one within twice its own ellipse from the
                    # middle of the chord.
                    reach = (max(2, half) if long else half) * _SPARE
                    lip = 0 if small * max(1, half) * _SPARE < 1 else _WHOLE
                    wide = reach * _hypot(rx * c, ry * s) + lip
                    high = reach * _hypot(rx * s, ry * c) + lip
                    # And never beyond the rough measure.
                    box = [
                        max(x + hx - wide, min(x, next_x) - out),
                        max(y + hy - high, min(y, next_y) - out),
                        min(x + hx + wide, max(x, next_x) + out),
                        min(y + hy + high, max(y, next_y) + out),
                    ]
                    _add(shape, box, min(rough, _PI * reach * big + 10 * lip))
                else:
                    _add(shape, [x, y, next_x, next_y], rough, out)
                shape.curved = True
        elif kind in ("c", "s", "q", "t"):
            points = [x, y]
            smooth = last in ("c", "s") if kind == "s" else kind == "t" and last in ("q", "t")
            # A mirrored control point is off by what the one before it was, and in a chain of t that adds up.
            off = (lean if smooth else 0) + step + (step + loose if kind == "t" else 0)
            lean = off if kind == "t" else step
            slack = 2 * off + loose
            if kind in ("s", "t"):
                points += (2 * x - cx, 2 * y - cy) if smooth else (x, y)
            for i in range(0, len(a), 2):
                points += (a[i] + dx, a[i + 1] + dy)
            _through(shape, points, 0 if kind in ("c", "s") else -1)
            shape.curved = True
            cx = points[-4]
            cy = points[-3]
        else:
            _through(shape, [x, y, next_x, next_y])
        shape.length += slack
        x = _held(next_x)
        y = _held(next_y)
        last = kind
    return shape


def _polyline(p: list[float], closed: bool, boxed: bool) -> _Shape:
    shape = _Shape(boxed)
    n = len(p) - (len(p) % 2)
    for i in range(0, n, 2):
        if i + 3 >= n and not closed:
            break
        j = i + 2 if i + 2 < n else 0
        _add(shape, [p[i], p[i + 1], p[j], p[j + 1]], _hypot(p[j] - p[i], p[j + 1] - p[i + 1]))
    return shape


def _shape_of(el: _Element, view: tuple[float, float, float], font: float, boxed: bool) -> _Shape | None:
    def get(name: str) -> float | None:
        # The names say what a percentage is a part of: x, cx, rx, width; y, cy, ry, height; r.
        whole = view[0 if "x" in name or "w" in name else 1 if "y" in name or "h" in name else 2]
        return _length(el.attributes.get(name), whole, font)

    def at(name: str) -> float:
        return get(name) or 0

    name = el.name
    if name == "path":
        # An arc changes only into the arc of another frame, so frames without one leave the arcs of the path as they
        # are.
        morphs = any(letter in child.attributes.get("values", "") for child in el.children for letter in "aA")
        shape = _path_shape(el.attributes.get("d", ""), boxed, [] if morphs else None)
        for child in el.children:
            frames = child.attributes.get("values", "").split(";")
            spreads: list[list[float]] = []
            # The frames are read once for what every arc is in all of them, and then measured with that.
            if morphs:
                for frame in frames:
                    _path_shape(frame, boxed, spreads)
            for frame in frames:
                other = _path_shape(frame, boxed, spreads)
                shape.length = max(shape.length, other.length)
                shape.segments = max(shape.segments, other.segments)
                shape.curved = shape.curved or other.curved
                for i, (a, b) in enumerate(zip(shape.boxes, other.boxes, strict=False)):
                    shape.boxes[i] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4])
                shape.boxes += other.boxes[len(shape.boxes) :]
        return shape
    if name in ("polyline", "polygon"):
        return _polyline(_numbers(el.attributes.get("points")), name == "polygon", boxed)
    if name == "line":
        return _polyline([at("x1"), at("y1"), at("x2"), at("y2")], False, boxed)
    if name == "rect":
        x = at("x")
        y = at("y")
        right = x + max(0, at("width"))
        bottom = y + max(0, at("height"))
        shape = _polyline([x, y, right, y, right, bottom, x, bottom], True, boxed)
        shape.curved = "rx" in el.attributes or "ry" in el.attributes
        return shape
    if name in ("circle", "ellipse"):
        # A radius below zero is no radius, and then the other one counts for both.
        wide = get("r" if name == "circle" else "rx")
        wide = max(-1, -1 if wide is None else wide)
        high = wide if name == "circle" else get("ry")
        high = max(-1, -1 if high is None else high)
        rx = max(0, high if wide < 0 else wide)
        ry = max(0, wide if high < 0 else high)
        x = at("cx")
        y = at("cy")
        shape = _Shape(boxed)
        shape.curved = True
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            _add(shape, [x, y + sy * ry, x + sx * rx, y], (_PI / 2) * max(rx, ry))
        return shape
    return None


def _plain_rect(el: _Element, shape: _Shape) -> bool:
    """True for one rectangle with level and upright sides, which a browser clips to without any mask."""
    return (
        shape.segments <= 5
        and "rx" not in el.attributes
        and "ry" not in el.attributes
        and not el.children
        and not any(c in "acqstACQST" for c in el.attributes.get("d", ""))
        and el.name not in ("circle", "ellipse")
        and all(b[0] == b[2] or b[1] == b[3] for b in shape.boxes)
    )


def _joining(scope: _Scope, checks: list[int]) -> float:
    """What joining the shapes of a clip path costs: the pairs of segments whose boxes meet.

    A shape that moves can meet every other one.
    """
    boxes = scope.boxes
    moving = scope.moving
    boxes.sort()
    found = 0
    knots = 0
    left = checks[0]
    count = len(boxes)
    for i, a in enumerate(boxes):
        _, a1, a2, a3, a4 = a
        for j in range(i + 1, count):
            b = boxes[j]
            if b[0] > a2:
                break
            left -= 1
            if left < 0:
                checks[0] = left
                return math.nan
            if b[1] > a3 or a1 > b[3]:
                continue
            if abs(a4) != abs(b[4]) and (abs(a4) in moving or abs(b[4]) in moving):
                continue
            if a4 > 0 and a4 == b[4]:
                knots += 1
            else:
                found += 1
    checks[0] = left
    return _PAIR * (found + scope.apart) + _KNOT * knots


def _targets_of(animation: dict[str, Any] | None) -> set[str]:
    """The ids of the parts a valid animation moves or changes."""
    clips = (animation or {}).get("clips", [])
    tracks = {track["target"] for clip in clips for track in clip.get("tracks", [])}
    morphs = {morph["target"] for clip in clips for morph in clip.get("morphs", [])}
    return {target[5:] for target in tracks if target.startswith("part:")} | morphs


def draw_work(root: _Element, animation: dict[str, Any] | None = None) -> tuple[float, float, bool]:
    """The work of the dashes and of the masks and clip paths, and whether shapes are too large.

    With an animation parts may move, grow and get a stroke.
    """
    animated = animation is not None
    targets = _targets_of(animation)
    view_box = _plain(root.attributes.get("viewBox"))
    view = _view_of(view_box[2] if len(view_box) > 2 else 1, view_box[3] if len(view_box) > 3 else 1)
    # An image can be shown stretched, cropped or at its own size, so the shortest side may fill the screen.
    whole = min(view[0], view[1], _PIXELS)
    scopes: dict[str, _Scope] = {}
    page = _Scope("page")
    largest: float = 0
    larger: float = 0

    def close(
        own: Matrix,
        outer: list[float],
        bounds: list[float],
        scope: _Scope | None,
        matrix: Matrix,
        uneven: float,
        group: bool,
        uses: Any,
    ) -> None:
        """Add what an element covers to its parent, and count its uses."""
        wide = max(0, bounds[2] - bounds[0])
        high = max(0, bounds[3] - bounds[1])
        scale = _scale_of(matrix)
        known = wide < _FAR and high < _FAR
        if not known:
            bounds[4] = 1
        reach = scale * max(wide, high) if known else math.nan
        extent = max(reach, 10 * whole) if bounds[4] else reach
        part = scale / whole
        area = math.nan if bounds[4] else wide * part * high * part
        if scope is not None:
            a, b, c, d = matrix[:4]
            skewed = uneven * _ratio(a * a + b * b + c * c + d * d, a * d - b * c)
            layer = max(_LAYER, (skewed * skewed) / _UNEVEN) if group else 1
            for kind, target in uses:
                scope.uses.append((kind, target, scale, _is_straight(matrix), extent, area, layer))
            if bounds[0] <= bounds[2]:
                _widen(outer, _moved(own, bounds[0], bounds[1], bounds[2], bounds[3]))
            outer[4] = max(outer[4], bounds[4])

    # Each entry holds an element and what it takes from its parent: scope, matrix, how uneven the view
    # boxes are, view, font size, stroke width, miter limit, dashes in one unit of length, whether the stroke is painted,
    # whether it is visible, whether strokes keep their width whatever the scale, whether it is in something with a mask
    # or clip path, whether an animation moves or changes it, what the parent covers, and whether the parent is a clip
    # path. An entry without an element closes one whose children are done.
    flat = _ratio(view[0] * view[0] + view[1] * view[1], view[0] * view[1])
    nothing = [_FAR, _FAR, -_FAR, -_FAR, 0]
    waiting: list[tuple[Any, ...]] = [
        (root, page, _SAME, flat, view, 16, 1, 4, 0, animated, True, False, False, False, nothing, False)
    ]
    while waiting:
        entry = waiting.pop()
        if entry[0] is None:
            close(*entry[1:])
            continue
        el, scope, matrix, uneven, view, font, width, miter, dash, painted, visible, still, used = entry[:13]
        moving, outer, clipped = entry[13:]
        name = el.name
        attributes = el.attributes
        if name in _NO_CONTENT:
            scope = None
        elif name in ("mask", "clipPath"):
            scope = _Scope(name)
            matrix = _SAME
            used = False
            moving = False
            scope.fitted = (
                attributes.get("maskContentUnits" if name == "mask" else "clipPathUnits") == "objectBoundingBox"
            )
            if name == "mask":
                user = attributes.get("maskUnits") == "userSpaceOnUse"
                sides = []
                for side in ("width", "height"):
                    size = _length(attributes.get(side), _MAX_NUMBER if user else 1, font)
                    sides.append(size if size is not None and size >= 0 else _MAX_NUMBER if user else 1.2)
                scope.region = (user, sides[0] * sides[1])
            if "id" in attributes:
                scopes.setdefault(attributes["id"], scope)
        # What moves with the whole clip path does not meet more of it.
        if animated and name != "clipPath":
            moving = moving or attributes.get("id") in targets or any(child.name == "animate" for child in el.children)
        # A transform of these two is ignored.
        own = _SAME if name in ("mask", "tspan") else _transform_of(attributes.get("transform"))
        matrix = _joined(matrix, own)
        if name == "svg" and el is not root:
            inner = _plain(attributes.get("viewBox"))
            w = _length(attributes.get("width"), view[0], font)
            h = _length(attributes.get("height"), view[1], font)
            if w is None or w < 0:
                w = view[0]
            if h is None or h < 0:
                h = view[1]
            view = _view_of(w, h)
            if len(inner) == 4 and inner[2] > 0 and inner[3] > 0:
                x = w / inner[2]
                y = h / inner[3]
                zoom = max(x, y)
                uneven *= _ratio(x * x + y * y, x * y)
                matrix = _joined(matrix, (zoom, 0, 0, zoom, 0, 0))
                view = _view_of(inner[2], inner[3])
        written = attributes.get("font-size")
        if written is not None:
            written = written.lower()
            if written in _FONTS:
                letter = _FONTS[written]
            elif written in ("smaller", "larger"):
                letter = font / 1.2 if written == "smaller" else font * 1.2
            else:
                letter = _length(written, font, font)
            if letter is not None and letter >= 0:
                font = min(letter, _MAX_FONT)
        written = attributes.get("stroke-width")
        if written is not None:
            thick = 1 if written.lower() == "initial" else _length(written, view[2], font)
            if thick is not None and thick >= 0:
                width = thick
        miter = max(miter, _length(attributes.get("stroke-miterlimit"), 1, font) or 0)
        written = attributes.get("stroke-dasharray")
        if written is not None:
            parts = _lengths(written, view[2], font, 4)
            if _NONE_RE.fullmatch(written):
                dash = 0
            # A list with a negative length is not valid and leaves the dashes of the parent.
            elif parts and all(part >= 0 for part in parts):
                period = 0.0
                for part in parts:
                    period += min(part, _MAX_DASH)
                dash = 0 if period < _ZERO else len(parts) / 2 / period
        # A binding or an animation can set the stroke of anything with an id.
        named = "id" in attributes
        written = attributes.get("stroke")
        painted = named or (painted if written is None else not _NONE_RE.fullmatch(written))
        shown = attributes.get("visibility", "").lower()
        if shown in ("visible", "initial", "hidden", "collapse"):
            visible = shown in ("visible", "initial")
        effect = attributes.get("vector-effect", "").lower()
        still = effect == "non-scaling-stroke" or (effect == "inherit" and still)
        scale = _scale_of(matrix)

        bounds: list[float] = [_FAR, _FAR, -_FAR, -_FAR, 1 if name == "svg" else 0]
        uses: list[tuple[str, str]] = []
        if scope is not None:
            for attribute, kind in (("mask", "mask"), ("clip-path", "clipPath")):
                reference = _REFERENCE_RE.fullmatch(attributes.get(attribute, "none"))
                if reference and reference[1]:
                    uses.append((kind, reference[1]))
            if uses:
                used = True
            lines = dash if painted else 0
            shape: _Shape | None = None
            if name in ("text", "tspan"):
                # No letter has an outline longer than about six times its size.
                shape = _Shape(False, 6 * font * el.letters, 20 * el.letters)
                bounds[4] = 1
            else:
                shape = _shape_of(el, view, font, used or scope.kind != "mask")
            if shape is not None:
                sums = scope.own
                line = width if painted else 0
                for x0, y0, x1, y1, _ in shape.boxes:
                    _widen(bounds, (x0, y0, x1, y1))
                x0, y0, x1, y1 = bounds[:4]
                if scope is page and shape.boxes:
                    side = (max(x1 - x0, y1 - y0) * scale) / whole
                    wide = line / _PIXELS if still else (line * scale) / whole
                    straight = not shape.curved and side <= _MAX_STRAIGHT
                    size = (min(side, 1) if straight else side) + wide
                    if not size <= largest:
                        largest = size
                    if not size <= 1:
                        more = (wide if wide < 1 else 1) * (side - 1) if straight and side > 1 else 0
                        larger += size - 1 + more
                if used:
                    # The corners of a stroke reach this far; a stroke that does not scale has no size in these units.
                    room = (line * miter) / 2
                    if shape.boxes:
                        _widen(bounds, (x0 - room, y0 - room, x1 + room, y1 + room))
                    if still and painted:
                        bounds[4] = 1
                if scope is not page:
                    sums[0] += _SHAPE + (_GROWN_SEGMENT if animated else _SEGMENT) * shape.segments
                    sums[1] += (shape.length * scale) / whole
                    if scope.kind == "clipPath":
                        scope.straight = not scope.shapes and _is_straight(matrix) and _plain_rect(el, shape)
                        scope.shapes += 1
                        # A browser skips what is hidden or not directly in the clip path, and a binding can hide what
                        # has an id.
                        if visible and not named and not bounds[4] and clipped:
                            scope.sure += 1
                        if moving:
                            scope.moving.add(scope.shapes)
                        scope.apart += len(shape.boxes) * (len(scope.boxes) if moving else scope.moved)
                        if moving:
                            scope.moved += len(shape.boxes)
                        for x0, y0, x1, y1, knot in shape.boxes:
                            number = -scope.shapes if knot < 0 else scope.shapes
                            scope.boxes.append((*_moved(matrix, x0, y0, x1, y1), number))
                if lines > 0:
                    if still:
                        # The pattern is in pixels of the screen.
                        count = ((shape.length * scale) / whole) * _PIXELS * lines
                        sums[3] += count * width
                        sums[4] += count
                    else:
                        count = shape.length * lines
                        sums[2] += count
                        sums[3] += (count * width * scale * _PIXELS) / whole
        if used:
            waiting.append((None, own, outer, bounds, scope, matrix, uneven, name in ("g", "svg"), uses))
        clipped = name == "clipPath"
        waiting.extend(
            (child, scope, matrix, uneven, view, font, width, miter, dash)
            + (painted, visible, still, used, moving, bounds, clipped)
            for child in reversed(el.children)
        )

    checks = [_MAX_CHECKS]
    joins = 0.0

    def total_of(scope: _Scope, deep: int) -> list[float]:
        nonlocal joins
        if scope.total is not None:
            return scope.total
        total = list(scope.own)
        if scope.busy or deep > _MAX_REFERENCES_DEEP:
            return [math.nan, 0, 0, 0, 0, 0]
        scope.busy = True
        if scope.kind == "clipPath" and scope.shapes > 1 and scope.sure <= _JOINED_SHAPES:
            joins += _joining(scope, checks)
        for kind, reference, by, straight, extent, area, layer in scope.uses:
            target = scopes.get(reference)
            if target is None or target.kind != kind:
                # A browser makes a layer for a mask that does not exist too.
                target = _Scope(kind)
            inner = total_of(target, deep + 1)
            total[0] += _USE
            if not animated and target.straight and target.shapes == 1 and not target.uses and straight:
                continue
            scale = extent if target.fitted else by
            user, size = target.region
            most = _MASK_USE if kind == "mask" or target.uses else _CLIP_USE
            covered = size * ((by / whole) * (by / whole) if user else area)
            total[0] += inner[0]
            total[1] += inner[1] * scale
            total[2] += inner[2]
            total[3] += inner[3] * scale
            total[4] += inner[4] * scale
            price = most * (_at_most(_SPREAD * covered, 1) if scope is page and not animated else 1) + inner[5]
            total[5] += price * (layer if kind == "mask" else 1)
        scope.busy = False
        scope.total = total
        return total

    everything = list(total_of(page, 0))
    # A browser also follows the references of what nothing uses.
    for scope in scopes.values():
        if scope.total is None:
            everything = [a + b for a, b in zip(everything, total_of(scope, 0), strict=True)]
    grown = _GROWN if animated else 1
    count = everything[2] + everything[4] * grown
    wider = (everything[3] * grown) / 1000 + (_DASH_WIDE * everything[2] if animated else 0)
    return (
        _DASH * count + _at_most(wider, _DASH_WIDE * count),
        everything[0] + everything[5] + _LENGTH * everything[1] + joins,
        not (largest <= _MAX_LARGER and larger <= _MAX_LARGER_SUM),
    )
