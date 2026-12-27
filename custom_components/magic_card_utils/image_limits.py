"""What a library image may cost to draw.

An image with very many dashes, or with heavy masks or clip paths, can freeze the page of everyone who opens the
dashboard. The work of an image is estimated from its markup, and a save over the limit is refused. Magic Card
src/svg-image/draw-limits.ts does the same sums in the same order and must refuse the same images, so a change here is
a change there. Every number is held within _FAR, so no sum gives infinity or NaN.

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
# A dash, and the most a dash costs more when its line is wide.
_DASH = 0.005
_DASH_WIDE = 0.3
_MASK_USE = 4
_CLIP_USE = 1.5
_RECT_CLIP_USE = 0.1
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
_FAR = 1e9
_NEAR = 1e-9
_PI = 3.141592653589793

_MESSAGES = {
    contract.REASON_TOO_MANY_DASHES: (
        "The dashed lines hold too many dashes and could freeze the page. Make the dashes longer or the lines shorter"
    ),
    contract.REASON_MASKS_TOO_HEAVY: (
        "The masks and clip paths take too long to draw and could freeze the page. Use fewer or simpler ones"
    ),
}

# Every run is possessive: a value can be a megabyte, and a run that gives characters back could take a square of that.
_NUMBER = r"[+-]?+(?:[0-9]++(?:[.][0-9]*+)?+|[.][0-9]++)(?:[eE][+-]?+[0-9]++)?+"
_PATH_RE = re.compile(rf"[A-Za-z]|{_NUMBER}")
_NUMBERS_RE = re.compile(_NUMBER)
_NUMBER_START_RE = re.compile(r"[+-]?[.]?[0-9]")
_LENGTHS_RE = re.compile(rf"({_NUMBER})(%|[a-zA-Z]*+)")
_TRANSFORM_RE = re.compile(r"([a-zA-Z]++)[ \t\r\n]*+\(([^()]*+)\)")
_UNITS = {"": 1, "px": 1, "rem": 16, "cm": 37.8, "mm": 3.78, "q": 0.945, "in": 96, "pt": 1.333, "pc": 16}
_COUNTS = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7, "z": 0}

_TAG_RE = re.compile(r"""<(/?)([A-Za-z][A-Za-z0-9]*+)((?:[^>"']++|"[^"]*+"|'[^']*+')*+)>""")
_ATTRIBUTE_RE = re.compile(r"""([^ \t\n\r\f=/>"']++)[ \t\n\r\f]*+=[ \t\n\r\f]*+(?:"([^"]*+)"|'([^']*+)')""")
_TEXT_SPACE_RE = re.compile(r"[ \t\r\n]++")
_FIRST_REF_RE = re.compile(r"#([A-Za-z][A-Za-z0-9_.-]*)")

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
_LENGTH_NAMES = frozenset(
    {
        "cx", "cy", "r", "rx", "ry", "x", "y", "x1", "y1", "x2", "y2", "width", "height", "viewBox",
        "stroke-width", "stroke-dasharray", "font-size",
    }
)  # fmt: skip
# The attributes that count, by their lower-case name.
_ATTRIBUTES = {
    name.lower(): name
    for name in (
        *_LENGTH_NAMES,
        *("id", "d", "points", "values", "transform", "mask", "clip-path", "maskContentUnits", "clipPathUnits"),
        *("vector-effect", "visibility"),
    )
}
_ELEMENTS = {name.lower(): name for name in (*contract.IMAGE_KEPT_ELEMENTS, contract.MORPH_ELEMENT)}
_NO_CONTENT = frozenset({"defs", "linearGradient", "radialGradient", "title"})

Matrix = tuple[float, float, float, float, float, float]
_SAME: Matrix = (1, 0, 0, 1, 0, 0)


class _Element:
    __slots__ = ("attributes", "children", "letters", "name")

    def __init__(self, name: str, attributes: dict[str, str]) -> None:
        self.name = name
        self.attributes = attributes
        self.children: list[_Element] = []
        self.letters = 0


class _Shape:
    """An outline, with the boxes of its segments when ``boxed``.

    The last number of a box names the shape of a cubic curve, and is -1 for any other segment.
    """

    __slots__ = ("boxed", "boxes", "length", "segments")

    def __init__(self, boxed: bool, length: float = 0, segments: int = 0) -> None:
        self.boxed = boxed
        self.length = length
        self.segments = segments
        self.boxes: list[tuple[float, float, float, float, int]] = []


class _Scope:
    """The page, a mask or a clip path."""

    __slots__ = ("boxes", "busy", "kind", "own", "shapes", "straight", "sure", "total", "uses")

    def __init__(self, kind: str) -> None:
        self.kind = kind
        # Work, drawn length, dashes, dashes by width, and dashes of strokes that do not scale.
        self.own: list[float] = [0, 0, 0, 0, 0]
        self.uses: list[tuple[str, str, float, bool]] = []
        # A clip path: the segments of its shapes, how many shapes surely draw, and whether only one plain rectangle does.
        self.boxes: list[tuple[float, float, float, float, int]] = []
        self.shapes = 0
        self.sure = 0
        self.straight = False
        self.total: list[float] | None = None
        self.busy = False


def draw_errors(svg: str) -> list[dict[str, Any]]:
    """The error of a valid drawing that would take too long to draw, or none."""
    reason = draw_limit(svg)
    return [{"path": "svg", "message": _MESSAGES[reason], "reason": reason}] if reason else []


def draw_limit(svg: str) -> str | None:
    """What makes a valid drawing too heavy to save, or None when it draws in time.

    The card parses markup as XML, where a name in another case is unknown and dropped, and falls back to HTML, where
    every case counts. Markup with such a name must pass both ways.
    """
    root, miscased = _tree(svg, any_case=False)
    reason = _limit(root)
    return reason or (_limit(_tree(svg, any_case=True)[0]) if miscased else None)


def _limit(root: _Element | None) -> str | None:
    if root is None:
        return None
    dashes, masks = draw_work(root)
    if dashes + masks <= _MAX_WORK:
        return None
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
    return value


def _held(x: float) -> float:
    return max(-_FAR, min(_FAR, x))


def _hypot(x: float, y: float) -> float:
    return math.sqrt(x * x + y * y)


def _numbers(text: str | None) -> list[float]:
    return [_held(float(m)) for m in _NUMBERS_RE.findall(text or "")]


def _lengths(text: str | None, side: float, font: float) -> list[float]:
    found = []
    for number, unit in _LENGTHS_RE.findall(text or ""):
        unit = unit.lower()
        if unit == "%":
            size = side / 100
        elif unit == "em":
            size = font
        elif unit in ("ex", "ch"):
            size = font / 2
        else:
            size = _UNITS.get(unit, 10)
        found.append(_held(float(number)) * size)
    return found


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


def _transformed(m: Matrix, text: str | None) -> Matrix:
    for name, arguments in _TRANSFORM_RE.findall(text or ""):
        v = _numbers(arguments)
        kind = name.lower()
        x = v[0] if v else 0
        y = v[1] if len(v) > 1 else 0
        t: Matrix = _SAME
        if kind == "matrix" and len(v) > 5:
            t = (v[0], v[1], v[2], v[3], v[4], v[5])
        elif kind == "translate":
            t = (1, 0, 0, 1, x, y)
        elif kind == "scale" and v:
            t = (x, 0, 0, y if len(v) > 1 else x, 0, 0)
        elif kind == "rotate":
            s, c = _turn(x)
            cx = v[1] if len(v) > 1 else 0
            cy = v[2] if len(v) > 2 else 0
            t = (c, s, -s, c, cx - c * cx + s * cy, cy - s * cx - c * cy)
        elif kind in ("skewx", "skewy"):
            s, c = _turn(x)
            tan = s / (1e-6 if abs(c) < 1e-6 else c)
            t = (1, 0, tan, 1, 0, 0) if kind == "skewx" else (1, tan, 0, 1, 0, 0)
        m = (
            m[0] * t[0] + m[2] * t[1],
            m[1] * t[0] + m[3] * t[1],
            m[0] * t[2] + m[2] * t[3],
            m[1] * t[2] + m[3] * t[3],
            m[0] * t[4] + m[2] * t[5] + m[4],
            m[1] * t[4] + m[3] * t[5] + m[5],
        )
    return tuple(_held(x) for x in m)  # type: ignore[return-value]


def _scaled(m: Matrix, by: float) -> Matrix:
    return (_held(m[0] * by), _held(m[1] * by), _held(m[2] * by), _held(m[3] * by), m[4], m[5])


def _scale_of(m: Matrix) -> float:
    return math.sqrt(max(m[0] * m[0] + m[1] * m[1], m[2] * m[2] + m[3] * m[3]))


def _is_straight(m: Matrix) -> bool:
    """A transform that keeps the sides of a rectangle level and upright."""
    return (abs(m[1]) < 1e-9 and abs(m[2]) < 1e-9) or (abs(m[0]) < 1e-9 and abs(m[3]) < 1e-9)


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


def _path_shape(d: str, boxed: bool) -> _Shape:
    """The outline of a path: never shorter than the drawn one, as a curve is no longer than the line through its points."""
    shape = _Shape(boxed)
    command = ""
    wanted = 0
    args: list[float] = []
    x = y = start_x = start_y = 0.0
    # The last control point, for the smooth curves.
    cx = cy = 0.0
    last = ""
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
        if kind == "m":
            start_x = next_x
            start_y = next_y
            command = "l" if relative else "L"
        elif kind == "a":
            chord = _hypot(next_x - x, next_y - y)
            rx = abs(a[0])
            ry = abs(a[1])
            small = min(rx, ry)
            if small == 0:
                _through(shape, [x, y, next_x, next_y])
            else:
                ratio = max(rx, ry) / max(small, _NEAR)
                around = 2 * _PI * max(rx, ry, (chord * ratio) / 2)
                length = around if a[3] else min((_PI / 2) * chord * ratio, around)
                _add(shape, [x, y, next_x, next_y], length, length / 2)
        elif kind in ("c", "s", "q", "t"):
            points = [x, y]
            if kind in ("s", "t"):
                smooth = last in ("c", "s") if kind == "s" else last in ("q", "t")
                points += (2 * x - cx, 2 * y - cy) if smooth else (x, y)
            for i in range(0, len(a), 2):
                points += (a[i] + dx, a[i + 1] + dy)
            _through(shape, points, 0 if kind in ("c", "s") else -1)
            cx = points[-4]
            cy = points[-3]
        else:
            _through(shape, [x, y, next_x, next_y])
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


def _shape_of(el: _Element, side: float, font: float, boxed: bool) -> _Shape | None:
    def get(name: str) -> float | None:
        found = _lengths(el.attributes.get(name), side, font)
        return found[0] if found else None

    def at(name: str) -> float:
        return get(name) or 0

    name = el.name
    if name == "path":
        shape = _path_shape(el.attributes.get("d", ""), boxed)
        for child in el.children:
            for frame in child.attributes.get("values", "").split(";"):
                other = _path_shape(frame, boxed)
                if other.length > shape.length:
                    shape = other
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
        return _polyline([x, y, right, y, right, bottom, x, bottom], True, boxed)
    if name in ("circle", "ellipse"):
        if name == "circle":
            rx = ry = max(0, at("r"))
        else:
            wide = get("rx")
            high = get("ry")
            rx = max(0, (wide if wide is not None else high) or 0)
            ry = max(0, (high if high is not None else wide) or 0)
        x = at("cx")
        y = at("cy")
        shape = _Shape(boxed)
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


def _joining(boxes: list[tuple[float, float, float, float, int]], checks: list[int]) -> float:
    """What joining the shapes of a clip path costs: the pairs of segments whose boxes meet."""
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
                return _FAR
            if b[1] > a3 or a1 > b[3]:
                continue
            if a4 >= 0 and a4 == b[4]:
                knots += 1
            else:
                found += 1
    checks[0] = left
    return _PAIR * found + _KNOT * knots


def draw_work(root: _Element) -> tuple[float, float]:
    """The work of the dashes and of the masks and clip paths."""
    view = _numbers(root.attributes.get("viewBox"))
    whole = max(view[2] if len(view) > 2 else 1, view[3] if len(view) > 3 else 1, _NEAR)
    scopes: dict[str, _Scope] = {}
    page = _Scope("page")

    # Each entry holds what an element takes from its parent: scope, matrix, the longest side of the user space, font
    # size, stroke width and dashes in one unit of length.
    waiting: list[tuple[_Element, _Scope | None, Matrix, float, float, float, float]]
    waiting = [(root, page, _SAME, whole, 16, 1, 0)]
    while waiting:
        el, scope, matrix, side, font, width, dash = waiting.pop()
        name = el.name
        attributes = el.attributes
        holder = name in ("mask", "clipPath")
        if name in _NO_CONTENT:
            scope = None
        elif holder:
            scope = _Scope(name)
            matrix = _SAME
            if "id" in attributes:
                scopes.setdefault(attributes["id"], scope)
        matrix = _transformed(matrix, attributes.get("transform"))
        if holder and attributes.get("maskContentUnits" if name == "mask" else "clipPathUnits") == "objectBoundingBox":
            matrix = _scaled(matrix, side)
        if name == "svg" and el is not root:
            box = _numbers(attributes.get("viewBox"))
            if len(box) == 4 and box[2] > 0 and box[3] > 0:
                w = (_lengths(attributes.get("width"), side, font) or [side])[0]
                h = (_lengths(attributes.get("height"), side, font) or [side])[0]
                matrix = _scaled(matrix, _held(max(w / box[2], h / box[3])))
                side = max(box[2], box[3])
        size = attributes.get("font-size")
        if size is not None:
            if "%" in size:
                letter = (font * (_numbers(size) or [100])[0]) / 100
            else:
                letter = (_lengths(size, side, font) or [font])[0]
            if letter >= 0:
                font = _held(letter)
        thick = _lengths(attributes.get("stroke-width"), side, font)
        if thick and thick[0] >= 0:
            width = thick[0]
        dashes = attributes.get("stroke-dasharray")
        if dashes is not None:
            items = _lengths(dashes, side, font)
            period = 0.0
            for item in items:
                period += item
            if "none" in dashes.lower() or (items and period == 0):
                dash = 0
            # A list with a negative length is not valid and leaves the dashes of the parent.
            elif items and all(item >= 0 for item in items):
                dash = _held(len(items) / 2 / period)
        scale = _scale_of(matrix)

        if scope is not None:
            for attribute, kind in (("mask", "mask"), ("clip-path", "clipPath")):
                reference = _FIRST_REF_RE.search(attributes.get(attribute, ""))
                if reference:
                    scope.uses.append((kind, reference[1], scale, _is_straight(matrix)))
            shape: _Shape | None = None
            if name in ("text", "tspan"):
                # No letter has an outline longer than about six times its size.
                shape = _Shape(False, 6 * font * el.letters, 20 * el.letters)
            elif dash > 0 or scope is not page:
                shape = _shape_of(el, side, font, scope.kind == "clipPath")
            if shape is not None:
                own = scope.own
                if scope is not page:
                    own[0] += _SHAPE + _SEGMENT * shape.segments
                    own[1] += (shape.length * scale) / whole
                    if scope.kind == "clipPath":
                        scope.straight = not scope.shapes and _is_straight(matrix) and _plain_rect(el, shape)
                        scope.shapes += 1
                        if "visibility" not in attributes and shape.segments:
                            scope.sure += 1
                        m0, m1, m2, m3, m4, m5 = matrix
                        for x0, y0, x1, y1, knot in shape.boxes:
                            a, b, c, d = m0 * x0, m0 * x1, m2 * y0, m2 * y1
                            xs = (a + c + m4, b + c + m4, a + d + m4, b + d + m4)
                            a, b, c, d = m1 * x0, m1 * x1, m3 * y0, m3 * y1
                            ys = (a + c + m5, b + c + m5, a + d + m5, b + d + m5)
                            scope.boxes.append((min(xs), min(ys), max(xs), max(ys), -1 if knot < 0 else scope.shapes))
                if dash > 0:
                    if attributes.get("vector-effect") == "non-scaling-stroke":
                        # The pattern is in pixels of the screen; an image of 1000 pixels is assumed.
                        count = ((shape.length * scale) / whole) * 1000 * dash
                        own[3] += count * width
                        own[4] += count
                    else:
                        count = shape.length * dash
                        own[2] += count
                        own[3] += (count * width * scale * 1000) / whole
        for child in reversed(el.children):
            waiting.append((child, scope, matrix, side, font, width, dash))

    checks = [_MAX_CHECKS]
    joins = 0.0

    def total_of(scope: _Scope, deep: int) -> list[float]:
        nonlocal joins
        if scope.total is not None:
            return scope.total
        total = list(scope.own)
        if scope.busy:
            return total
        if deep > _MAX_REFERENCES_DEEP:
            return [_FAR, 0, 0, 0, 0]
        scope.busy = True
        if scope.kind == "clipPath" and scope.shapes > 1 and scope.sure <= _JOINED_SHAPES:
            joins += _joining(scope.boxes, checks)
        for kind, reference, scale, straight in scope.uses:
            target = scopes.get(reference)
            if target is None or target.kind != kind:
                continue
            inner = total_of(target, deep + 1)
            rect = target.straight and target.shapes == 1 and not target.uses and straight
            use = _MASK_USE if kind == "mask" or target.uses else _RECT_CLIP_USE if rect else _CLIP_USE
            total[0] += use + (0 if rect else inner[0])
            if not rect:
                total[1] += inner[1] * scale
            total[2] += inner[2]
            total[3] += inner[3] * scale
            total[4] += inner[4] * scale
        total = [min(x, _FAR) for x in total]
        scope.busy = False
        scope.total = total
        return total

    everything = total_of(page, 0)
    count = everything[2] + everything[4]
    return (
        _DASH * count + min(_DASH_WIDE * count, everything[3] / 1000),
        everything[0] + _LENGTH * everything[1] + joins,
    )
