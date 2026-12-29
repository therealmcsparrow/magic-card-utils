"""Contract: mcu-library 1.9.0. Saved icons, shapes, theme presets, sliders and designs for Magic Card; the images part is library_images_contract.py, implemented in images.py.

TypeScript mirror (same version, field names and rules): magic-card
src/contracts/mcu-library.ts. Decision records: magic-card docs/adr/0018, 0020, 0022 and 0027.
Revision 2 (2026-10-18, before any implementation): spike S1 passed, provider rules added below;
the command and storage part is unchanged.
Revision 3 (2026-10-18, epic C, nothing released yet, ADR 0020): theme presets store and
commands; optional author / description on icons, shapes and theme presets; the panel's theme
backend adapter gains `presets`. Animations stay in animations.py (no migration, no new command).
Revision 4 (2026-10-18, epic E1, CEO 2026-10-18: entry points in the Library view AND an "Editors"
tab; nothing released yet, ADR 0020 / 0027): the panel gets "Library" and "Editors" tabs that host
Magic Card's SVG editor and shape editor without a card (section "Editors in the panel"). No new
command, no storage change, no Python change. The theme presets adapter shape is settled: the panel
side changes (section "Theme editor backend adapter").
Revision line 2026-10-19 (contract change approved at the Plan Gate, CEO: "The editors tab in magic card
utils should be the icons tab and only be for icons. And it should be ordered before the shape tab"):
PANEL_TABS was Templates, Animations, Themes, Library, Icons, Shapes (superseded by the next line). The "Editors" tab is gone; the
Icons tab hosts <mc-library-view context="mcu-panel" kinds=["icon"]> (saved icons with New icon, Edit,
Rename, Delete, Export) and replaces the recent lists. The recent-items constant is removed. No command, storage or
revision number change.
Second revision line 2026-10-19 (CEO: "The library tab should be next to templates"): PANEL_TABS is now
Templates, Library, Animations, Themes, Icons, Shapes. Arrow-key order follows the tab bar; the panel still
opens on Templates, or on the remembered Themes tab / ?animation= / ?theme= deep link, which name a tab id.

Implementation: library.py (Store, validation, commands) and
www/magic_card_utils_library.js (frontend provider), registered in __init__.py with
homeassistant.components.frontend.add_extra_js_url(hass, PROVIDER_URL) so it loads on every page.
The panel gets a "Library" tab later (list, rename, delete); not part of 1.0.0 (the card editor's
library view covers icons, shapes and animations; the theme editor covers theme presets).
(r4) Superseded: the "Library" tab is in scope now, see "Editors in the panel".

Storage: Store(hass, STORAGE_VERSION, STORAGE_KEY_ICONS) -> {"icons": {id: SavedIcon}},
Store(hass, STORAGE_VERSION, STORAGE_KEY_SHAPES) -> {"shapes": {id: SavedShape}} and (r3)
Store(hass, STORAGE_VERSION, STORAGE_KEY_THEME_PRESETS) -> {"theme_presets": {id: SavedThemePreset}}.
Entries that fail validation on load are dropped with a warning (as animations.py does). The new
store needs no migration (it starts empty); the icons and shapes stores keep STORAGE_VERSION 1
(author / description are optional, old entries stay valid).
(1.5.0) Store(hass, STORAGE_VERSION, STORAGE_KEY_SLIDERS) -> {"sliders": {id: SavedSlider}}, a new store that starts empty.
(1.7.0) Store(hass, STORAGE_VERSION, STORAGE_KEY_DESIGNS) -> {"designs": {id: SavedDesign}}, a new store that starts empty.

Commands (``type``: request -> result). Reads: any authenticated user (cards render for non-admin
users), registered with @callback or @async_response, never @require_admin. Writes:
@require_admin + @async_response.
- CMD_ICONS_LIST    {} -> {icons: [IconSummary]}
- CMD_ICONS_GET     {ids: [str] (1..100)} -> {icons: [SavedIcon]}  (unknown ids left out)
- CMD_ICONS_SAVE    {icon: SavedIconInput, base_updated_at?: str} -> {icon: SavedIcon}
- CMD_ICONS_DELETE  {icon_id: str} -> {}  (unknown id: success)
- CMD_SHAPES_LIST   {} -> {shapes: [SavedShape]}
- CMD_SHAPES_SAVE   {shape: SavedShapeInput, base_updated_at?: str} -> {shape: SavedShape}
- CMD_SHAPES_DELETE {shape_id: str} -> {}
- (r3) CMD_THEME_PRESETS_LIST   {} -> {theme_presets: [SavedThemePreset]}  (full items)
- (r3) CMD_THEME_PRESETS_SAVE   {theme_preset: SavedThemePresetInput, base_updated_at?: str}
                                 -> {theme_preset: SavedThemePreset}
- (r3) CMD_THEME_PRESETS_DELETE {theme_preset_id: str} -> {}  (unknown id: success)
- (1.5.0) CMD_SLIDERS_LIST   {} -> {sliders: [SliderSummary]}  (parts in place of drawings)
- (1.5.0) CMD_SLIDERS_GET    {ids: [str] (1..100)} -> {sliders: [SavedSlider]}  (unknown ids left out)
- (1.5.0) CMD_SLIDERS_SAVE   {slider: SavedSliderInput, base_updated_at?: str} -> {slider: SavedSlider}
                              (id is optional: without one the server makes a new id)
- (1.5.0) CMD_SLIDERS_DELETE {slider_id: str} -> {}  (unknown id: success)
- (1.7.0) CMD_DESIGNS_LIST   {} -> {designs: [SavedDesign]}  (full items)
- (1.7.0) CMD_DESIGNS_GET    {ids: [str] (1..100)} -> {designs: [SavedDesign]}  (unknown ids left out)
- (1.7.0) CMD_DESIGNS_SAVE   {design: SavedDesignInput, base_updated_at?: str} -> {design: SavedDesign}
                              (id is optional: without one the server makes a new id)
- (1.7.0) CMD_DESIGNS_DELETE {design_id: str} -> {}  (unknown id: success)
- CMD_SUBSCRIBE     {} -> events {action: "saved", kind: "icons", icon: IconSummary}
                              | {action: "saved", kind: "shapes", shape: SavedShape}
                              | {action: "saved", kind: "theme_presets", theme_preset: SavedThemePreset}
                              | {action: "saved", kind: "sliders", slider: SliderSummary}
                              | {action: "saved", kind: "designs", design: SavedDesign}
                              | {action: "deleted", kind, id}
  (dispatcher signal SIGNAL_LIBRARY_UPDATED; no initial state. Clients ignore a kind they do not know.)

Save: validate -> id new and count at cap -> library_full -> base_updated_at given and != stored
updated_at -> conflict -> created_at kept (new: now), updated_at = now (UTC ISO 8601) -> Store save
-> signal -> result. Exceptions: log, answer save_failed.

Validation (defence in depth; Magic Card sanitises every SVG again before use):
- id: LIBRARY_ID_RE. name: str, 1..MAX_NAME_LENGTH after strip. keywords: optional list of at
  most MAX_KEYWORDS str of 1..32 chars.
- (r3) author: optional str, 1..AUTHOR_MAX_CHARS after strip; description: optional str,
  1..DESCRIPTION_MAX_CHARS after strip. On icons, shapes and theme presets. Stored stripped.
- icon.svg: str, <= ICON_MAX_BYTES UTF-8, stripped text starts with "<svg"; every element name
  (regex <\\s*([A-Za-z][\\w:.-]*)) in SVG_ELEMENTS (case-insensitive); no attribute matching
  ATTR_DENY_RE; none of TEXT_DENY (case-insensitive); every url( is url(#...). (r4) Nested <g>
  (up to 4 levels from the SVG editor) passes unchanged; depth is not checked.
- icon.path / icon.secondary_path: str matching PATH_RE, <= ICON_MAX_BYTES. view_box: four finite
  numbers, width and height > 0. An empty path is valid (a lines-only icon, or an imported icon
  not yet opened in the SVG editor; the editor warns).
- shape.shape: dict, compact JSON <= SHAPE_MAX_BYTES, keys subset of SHAPE_KEYS, points (if any) a
  list of at most MAX_SHAPE_POINTS dicts. Free paths carry the editor's computed padding; the
  server does not check it.
- (r3) theme_preset.doc: dict, compact JSON (json.dumps separators (",", ":"), ensure_ascii=False,
  allow_nan=False) <= THEME_PRESET_MAX_BYTES UTF-8; every key matches THEME_VAR_RE or is "modes";
  "modes" (optional) is a dict with keys only "light" / "dark", each a dict with THEME_VAR_RE keys;
  every value is a str of at most THEME_VALUE_MAX_CHARS or an int / float that is finite and not a
  bool. Values with external URLs and card-mod-* keys are ACCEPTED as they are (CEO 2026-10-18:
  the importing editor keeps them and shows a warning that lists them; the server never strips,
  rewrites or fetches). No contrast or required-variable checks (a preset is a starting point).
- (1.5.0) slider: compact JSON without created_at / updated_at <= SLIDER_MAX_BYTES UTF-8. values: dict with keys
  in SLIDER_VALUE_KEYS; every value is text, a finite number, a bool, or a list / object of those nested at most
  SLIDER_VALUE_MAX_DEPTH deep. drawings (optional): dict with keys in DRAWING_PARTS; each part has svg and optional
  colour "slider", track also fit "repeat", handle also width / height (finite numbers, stored held between
  DRAWING_HANDLE_MIN_PX and DRAWING_HANDLE_MAX_PX). The svg texts together <= SLIDER_DRAWINGS_MAX_BYTES UTF-8.
  svg: plain shapes only, see slider_drawings.py. Empty drawings are not stored.
- (1.6.0) slider values.slider_animations: list of 1..SLIDER_ANIMATIONS_MAX dicts with preset (SLIDER_ANIMATION_PRESETS)
  and optional id, target, trigger, state, color, duration, delay, easing, iterations, direction, intensity, strength.
  No other key: an entity belongs to the card that uses the slider. One bad entry refuses the value. A text is at most
  SLIDER_ANIMATION_TEXT_CHARS UTF-16 units; id and state hold no template; color, duration, delay and easing are
  printable ASCII. Magic Card takes exactly the same entries (src/look-editor/slider/saved-values.ts).
- (1.7.0; 1.8.0 adds bar, graphs, clock, weather, forecast, separator) design: the look of a button or a gauge. Compact JSON without created_at / updated_at <= DESIGN_MAX_BYTES UTF-8.
  module: "button" or "gauge", and it stays what it was when the design was made. values: dict with keys in
  DESIGN_VALUE_KEYS[module]; every value is text, a finite number, a bool, or a list / object of those nested at most
  SLIDER_VALUE_MAX_DEPTH deep. No text holds a template, and no key at any depth names an entity (DESIGN_ENTITY_KEY_RE):
  the entity belongs to the card that uses the design. states: dict with keys in BUTTON_STATES, each an object with keys
  in BUTTON_STATE_KEYS. feedback: {enabled?: bool, wait?: 1..60, show?: 0.5..10}, in seconds. severity: colour ranges on
  a scale of 0 to 100; Magic Card fits them to the range of the card.
- (1.7.0) parts and layers, in the values of a slider or a design: moved or styled parts (names in PART_NAMES[module],
  settings within PART_LIMITS) and at most MAX_LAYERS own layers. A drawing of a layer follows the rules of the slider
  drawings, <= LAYER_SVG_MAX_BYTES, all of them together <= LAYERS_SVG_MAX_BYTES. Magic Card takes exactly the same
  (src/parts/values.ts).
Error codes below; field errors as error["errors"] = [{path, message}] (as animations.py).

Theme editor backend adapter (r3, www/magic_card_utils_panel.js, magic-card theme-editor 1.1.0):
the Themes tab sets backend.presets = {list, save, remove} on top of the three theme_presets
commands (list -> theme_presets; save(input, base_updated_at?) -> theme_preset; remove(id)), and
rejects with an Error carrying `code` (and `errors`) as the other adapter methods do. The panel
sets `presets` only when this integration registers the commands (always, from this version on).
(r4) Shape of record = magic-card ThemePresetStore: list() resolves the LIST itself
(res.theme_presets, [] when absent), save() resolves the ITEM itself (res.theme_preset), remove()
resolves nothing. _createPresetBackend changes from {theme_presets: [...]} / {theme_preset: {...}}
to that. Magic Card keeps reading both shapes, so the change is safe in any update order. The same
adapter object is passed to the Library tab's <mc-library-view> as `presets`.

Editors in the panel (r4, www/magic_card_utils_panel.js; magic-card svg-editor 1.0.0 r5 "Hosts",
preset-transfer 1.0.0 r2 context 'mcu-panel'):
- Tabs PANEL_TABS: Templates, Library, Animations, Themes, Icons, Shapes, Images (2026-10-19: the Editors tab became Icons; Library moved next to Templates;
  Images is described in library_images_contract.py).
- Loading: _ensureMagicCard() as the other tabs do, then window.MagicCard.loadEditor(), then
  window.MagicCard.loadSvgEditor() / loadShapeEditor() on first use, and loadTransfer() for the
  Library tab. No new file in Magic Card; nothing from another host; no card element.
- Version gate, one rule and one message: window.MagicCard.version (a card that exposes none is too old)
  is compared with MIN_MAGIC_CARD_FOR_EDITORS (a panel JS constant, YYYY.M.N with an optional -pre.release).
  The three numbers decide first; with equal numbers a release is newer than its pre-releases and two
  pre-releases compare field by field (numbers numerically), so 2026.10.11-beta.1 and 2026.10.11 both
  satisfy a minimum of 2026.10.11-beta.1. Too old -> "Drawing icons and shapes here needs Magic Card
  <MIN_MAGIC_CARD_FOR_EDITORS> or newer. Update Magic Card." Internal sanity checks fail into that
  same message without naming a cause: loadEditor or a loader missing (read from window.MagicCard again
  after loadEditor(), which adds them to it), and customElements.get(tag).contractRevision (also
  <mc-library-view>) missing or < EDITORS_MIN_CONTRACT_REVISION. Two plain messages remain: no Magic Card
  -> "Install Magic Card to draw icons and shapes here."; a genuine load failure (resource URL import
  failed, loader false or thrown, element not defined) -> "The editor files could not be loaded from
  Magic Card. Reload the page and try again." Neither talks about versions.
- Shell _openEditor({kind, id?, opener}): hides the tab bar and content, mounts <mc-svg-editor
  host="mcu"> (source blank or {kind: "library", id}, savedId) or <mc-shape-studio host="mcu"> (value
  from shapes_list for Edit, unset for New) in a host filling the content area; keeps hass current;
  focuses the element; refreshes lists on mc-svg-save / mc-shape-save; on mc-svg-close /
  mc-shape-close removes it, shows the tab and returns focus to the opener (or its data-focus-key
  replacement).
- Library tab: <mc-library-view> with context "mcu-panel", hass, presets; its "New icon", "New shape"
  and row "Edit" fire mc-library-open {kind, id?} -> _openEditor.
- Icons tab (2026-10-19): a second <mc-library-view> with context "mcu-panel", kinds ["icon"], hass, presets.
  New icon and row Edit fire mc-library-open {kind: "icon", id?} -> _openEditor. Empty state: "No icons here
  yet." with New icon. Admin gating as the Library tab. The old tab id "editors" still resolves to "icons".
- Accessibility: tablist pattern as today, real buttons >= 24 x 24 CSS px, focus return, 200 % zoom.

Frontend provider (www/magic_card_utils_library.js, rules from spike S1 on HA core 2026.10.2):
- ESM, whole body in try/catch, no innerHTML, <= PROVIDER_MAX_BYTES unminified. The only DOM write is a
  Google Fonts <link rel="stylesheet" data-mc-font> in document.head, and only while the google_fonts
  option is on; document is otherwise read only to find <home-assistant> for the active theme.
- At load, synchronously: window.customIcons = window.customIcons || {}; then add
  customIcons[ICON_PREFIX] = {getIcon, getIconList}. Never replace window.customIcons. Set
  window.magicCardUtils at once too ({apiVersion, ready, shapes: {get, ids}}).
- window.hassConnection (Promise of {auth, conn}) may not exist when the script runs: check at once,
  poll every CONNECTION_POLL_MS with one timer, give up after CONNECTION_WAIT_MS. Never touch
  window.hassConnectionReady.
- getIcon(name): saved icon -> {path, secondaryPath?, viewBox, mc_svg}; unknown name or any error
  -> BLANK_ICON ({path: "", viewBox: "0 0 24 24"}), never rejects. getIconList(): live list each
  call (HA caches it per page load: a new icon shows in HA's picker after a reload).
- HA draws only path / secondaryPath (single-colour silhouette); Magic Card draws mc_svg.
- Events on window after first load and every change: "iconset-registered" and
  "mcu-library-changed" {kind, ids} for icons and shapes. (r3) theme_presets events are ignored
  by the provider (cards never use theme presets).
- (r5) The shapes are read lazily: `ready` covers the subscription only; the first shapes.get / shapes.ids
  sends shapes_list once per page (undefined until the answer, then mcu-library-changed kind shapes, ids []).
  A page with no card that uses a shape ref never downloads the shapes (up to MAX_SHAPES x SHAPE_MAX_BYTES).
- Safe mode skips the script; companion apps and ingress are not verified.
"""

from __future__ import annotations

import re
from typing import Literal, NotRequired, TypedDict

MCU_LIBRARY_CONTRACT_VERSION = "1.9.0"
MCU_LIBRARY_CONTRACT_REVISION = 7
PROVIDER_API_VERSION = 1

STORAGE_VERSION = 1
STORAGE_KEY_ICONS = "magic_card_utils.icons"
STORAGE_KEY_SHAPES = "magic_card_utils.shapes"
STORAGE_KEY_THEME_PRESETS = "magic_card_utils.theme_presets"
STORAGE_KEY_SLIDERS = "magic_card_utils.sliders"
STORAGE_KEY_DESIGNS = "magic_card_utils.designs"
SIGNAL_LIBRARY_UPDATED = "magic_card_utils_library_updated"

PROVIDER_URL = "/magic_card_utils_static/magic_card_utils_library.js"
PROVIDER_MAX_BYTES = 10 * 1024
CONNECTION_POLL_MS = 50
CONNECTION_WAIT_MS = 30_000
ICON_PREFIX = "mcu"

# (r4) Panel side, mirrored as constants in www/magic_card_utils_panel.js (the panel is plain JS).
PANEL_TABS = ("templates", "library", "animations", "themes", "icons", "shapes", "images")
# magic-card svg-editor SVG_EDITOR_MCU_MIN_REVISION: the element revision that has host "mcu".
EDITORS_MIN_CONTRACT_REVISION = 5

CMD_ICONS_LIST = "magic_card_utils/icons_list"
CMD_ICONS_GET = "magic_card_utils/icons_get"
CMD_ICONS_SAVE = "magic_card_utils/icons_save"
CMD_ICONS_DELETE = "magic_card_utils/icons_delete"
CMD_SHAPES_LIST = "magic_card_utils/shapes_list"
CMD_SHAPES_SAVE = "magic_card_utils/shapes_save"
CMD_SHAPES_DELETE = "magic_card_utils/shapes_delete"
CMD_THEME_PRESETS_LIST = "magic_card_utils/theme_presets_list"
CMD_THEME_PRESETS_SAVE = "magic_card_utils/theme_presets_save"
CMD_THEME_PRESETS_DELETE = "magic_card_utils/theme_presets_delete"
CMD_SLIDERS_LIST = "magic_card_utils/sliders_list"
CMD_SLIDERS_GET = "magic_card_utils/sliders_get"
CMD_SLIDERS_SAVE = "magic_card_utils/sliders_save"
CMD_SLIDERS_DELETE = "magic_card_utils/sliders_delete"
CMD_DESIGNS_LIST = "magic_card_utils/designs_list"
CMD_DESIGNS_GET = "magic_card_utils/designs_get"
CMD_DESIGNS_SAVE = "magic_card_utils/designs_save"
CMD_DESIGNS_DELETE = "magic_card_utils/designs_delete"
CMD_SUBSCRIBE = "magic_card_utils/subscribe_library"

LIBRARY_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}\Z")
MAX_NAME_LENGTH = 80
MAX_KEYWORDS = 10
MAX_GET_IDS = 100
AUTHOR_MAX_CHARS = 80
DESCRIPTION_MAX_CHARS = 280
ICON_MAX_BYTES = 32 * 1024
SHAPE_MAX_BYTES = 8 * 1024
MAX_ICONS = 500
MAX_SHAPES = 200
MAX_SHAPE_POINTS = 64
MAX_THEME_PRESETS = 100
THEME_PRESET_MAX_BYTES = 32 * 1024
THEME_VALUE_MAX_CHARS = 1024
MAX_SLIDERS = 100
SLIDER_MAX_BYTES = 80 * 1024
SLIDER_DRAWINGS_MAX_BYTES = 32 * 1024
SLIDER_VALUE_MAX_DEPTH = 8
MAX_DESIGNS = 100
DESIGN_MAX_BYTES = 48 * 1024
DRAWING_HANDLE_MIN_PX = 8
DRAWING_HANDLE_MAX_PX = 96
DRAWING_PARTS = ("track", "fill", "handle")
# The look and colours of a slider, and min, max and step when they are filled in. The keys that belong to the card
# where it is used are not here: entities, direction, live, stops, snap and tick_every. Same list as magic-card src/contracts/mcu-library.ts SLIDER_VALUE_KEYS.
SLIDER_VALUE_KEYS = frozenset(
    {
        "track_style", "track_thickness", "track_radius", "segments", "segment_gap", "glass_blur", "fill_mode",
        "slider_color_to", "use_entity_color", "show_icon", "icon", "icon_position", "thumb", "thumb_size",
        "thumb_border", "thumb_border_color", "thumb_glow", "thumb_icon", "value_position", "ticks", "show_limits",
        "track_shape", "track_shape_options", "slider_color", "track_color", "show_value",
        "slider_animations", "parts", "layers", "severity", "range_style", "range", "range_gap", "min", "max", "step",
    }
)
# The look of a button or a gauge. Entity, attribute, actions, range and whether a gauge can be turned belong to the card.
# Same lists as magic-card src/contracts/mcu-library.ts DESIGN_VALUE_KEYS.
DESIGN_VALUE_KEYS: dict[str, frozenset[str]] = {
    "button": frozenset(
        {
            "button_options", "button_style", "icon", "icon_color", "use_entity_color", "show_state", "design", "states", "feedback",
            "parts", "layers",
        }
    ),
    "gauge": frozenset(
        {
            "gauge_style", "start_angle", "end_angle", "cap", "range_gap", "minor_ticks", "value_position", "needle", "needle_style", "needle_color", "track_color", "range_style", "show_name",
            "show_unit", "show_min_max", "ticks", "thickness", "size", "value_size", "value_range_color", "severity",
            "design", "parts", "layers",
        }
    ),
    "bar": frozenset("bar_height bar_color bar_background show_value direction severity bar_options design parts layers".split()),
    "graphs": frozenset(
        "line_color line_width fill fill_color show_points show_labels curve line_style grid_lines show_extremes "
        "show_last lower_bound upper_bound severity design parts layers".split()
    ),
    "clock": frozenset(
        "show_seconds show_date date_format format_12h clock_face marks numerals second_hand leading_zero date_place "
        "design parts layers".split()
    ),
    "weather": frozenset("animated_icons show_temperature show_condition show_forecast forecast_days weather_layout item_gap day_names design parts layers".split()),
    "forecast": frozenset("animated_icons num_forecasts show_temperature show_precipitation show_wind forecast_layout item_gap day_names temp_bar design parts layers".split()),
    "separator": frozenset("separator_style separator_color separator_width direction line_shape design parts layers".split()),
    "light": frozenset("show_brightness show_color_temp show_color show_effect compact light_options design parts layers".split()),
}
BUTTON_STATES = frozenset({"off", "on", "unavailable", "pressed", "busy", "done", "failed"})
BUTTON_STATE_KEYS = frozenset({"design", "icon", "icon_color", "label"})
BUTTON_FEEDBACK_SECONDS = {"wait": (1, 60), "show": (0.5, 10)}
DESIGN_ENTITY_KEY_RE = re.compile(r"(?:^|_)(?:entity(?:_ids?)?|entities)$")
# Moved or styled parts and own layers of a design. Same names and limits as magic-card
# src/contracts/parts.ts 1.3.0.
PART_NAMES: dict[str, frozenset[str]] = {
    "button": frozenset({"icon", "label", "state", "background"}),
    "gauge": frozenset({"arc", "ranges", "ticks", "needle", "value", "unit", "name", "limits"}),
    "slider": frozenset({"track", "fill", "handle", "handle_high", "value", "value_high", "icon", "ticks"}),
    "bar": frozenset({"track", "fill", "value"}),
    "graphs": frozenset({"line", "area", "points", "name", "meta"}),
    "clock": frozenset({"time", "date", "face", "marks", "hour", "minute", "second", "background"}),
    "weather": frozenset({"icon", "temperature", "condition", "forecast", "background"}),
    "forecast": frozenset({"day", "label", "icon", "temperature", "low", "rain", "wind", "range", "background"}),
    "separator": frozenset({"line"}),
    "light": frozenset({
        "background", "icon", "name", "state", "brightness", "brightness_fill", "temperature", "color", "effect", "value",
    }),
}
PART_LIMITS = {
    "x": (-100, 100), "y": (-100, 100), "scale": (0.2, 4), "rotate": (-180, 180), "opacity": (0, 1),
    "font_size": (6, 96), "font_weight": (100, 900), "letter_spacing": (-5, 20), "border_width": (0, 12),
    "radius": (0, 100), "padding": (0, 40),
    "w": (20, 400), "h": (20, 400), "skew_x": (-60, 60), "skew_y": (-60, 60),
    "blur": (0, 20), "brightness": (0, 3), "saturate": (0, 3), "hue": (-180, 180),
}
BORDER_STYLES = ("solid", "dashed", "dotted", "double")
BORDER_SIDES = ("top", "right", "bottom", "left")
GRADIENT_TYPES = ("linear", "radial", "conic")
GRADIENT_STOPS = (2, 6)
SHADOWS_MAX = 3
LOOKS_MAX = 8
LOOK_MODES = ("on", "off", "above", "below", "between", "state")
EFFECT_LIMITS = {
    "angle": (0, 360), "at": (0, 100), "offset": (-50, 50), "shadow_blur": (0, 50), "spread": (-20, 20),
    "outline_width": (0, 6), "corner": (0, 100), "side_width": (0, 12),
}
# the kind of every part, which says what settings it takes
PART_KINDS: dict[str, dict[str, str]] = {
    "button": {"icon": "icon", "label": "box", "state": "box", "background": "background"},
    "gauge": {
        "arc": "shape", "ranges": "shape", "ticks": "shape", "needle": "shape", "value": "label", "unit": "piece",
        "name": "box", "limits": "shape",
    },
    "slider": {
        "track": "surface", "fill": "surface", "handle": "surface", "handle_high": "surface",
        "value": "box", "value_high": "box", "icon": "icon", "ticks": "box",
    },
    "bar": {"track": "surface", "fill": "surface", "value": "box"},
    "graphs": {"line": "shape", "area": "shape", "points": "shape", "name": "box", "meta": "box"},
    "clock": {
        "time": "box", "date": "box", "face": "shape", "marks": "shape", "hour": "shape", "minute": "shape",
        "second": "shape", "background": "background",
    },
    "weather": {"icon": "icon", "temperature": "box", "condition": "box", "forecast": "box", "background": "background"},
    "forecast": {
        "day": "box", "label": "box", "icon": "icon", "temperature": "box", "low": "box", "rain": "box", "wind": "box",
        "range": "box",
        "background": "background",
    },
    "separator": {"line": "line"},
    "light": {
        "background": "background", "icon": "icon", "name": "box", "state": "box", "brightness": "surface",
        "brightness_fill": "surface", "temperature": "surface", "color": "surface", "effect": "box", "value": "box",
    },
}
_SHAPE = ("w", "h", "skew_x", "skew_y")
_FILTERS = ("shadows", "blur", "brightness", "saturate", "hue", "looks")
_FRAME = ("corners", "border_style", "borders")
# the settings added to the common ones, and to those of a background, by kind
KIND_KEYS: dict[str, tuple[str, ...]] = {
    "box": (*_SHAPE, *_FRAME, "gradient", "text_outline", *_FILTERS),
    "icon": (*_SHAPE, *_FRAME, *_FILTERS),
    "surface": (*_SHAPE, *_FRAME, "gradient", *_FILTERS),
    "background": (*_FRAME, "gradient", *_FILTERS),
    "line": (*_SHAPE, "corners", "border_style", "gradient", *_FILTERS),
    "shape": (*_SHAPE, "gradient", *_FILTERS),
    "label": (*_SHAPE, "gradient", "text_outline", *_FILTERS),
    "piece": ("text_outline", "looks"),
}
COMMON_KEYS = (
    "x", "y", "scale", "rotate", "hidden", "opacity", "color", "font_size", "font_weight", "font_family",
    "letter_spacing", "background", "border_width", "border_color", "radius", "padding", "shadow",
)
LAYER_EFFECT_KEYS = ("skew_x", "skew_y", "blur", "brightness", "saturate", "hue")
LAYER_LOOK_KEYS = (
    "x", "y", "w", "h", "rotate", "opacity", "color", "hidden", "font_size", "font_weight", "font_family",
    *LAYER_EFFECT_KEYS, "gradient", "shadows", "text_outline",
)
PART_SHADOWS = ("none", "soft", "strong", "glow")
LAYER_LIMITS = {
    "x": (-100, 200), "y": (-100, 200), "w": (1, 300), "h": (1, 300), "rotate": (-180, 180), "opacity": (0, 1),
    "duration": (0.2, 20),
}
LAYER_KIND_LIMITS = {
    "text": {"font_size": (6, 96), "font_weight": (100, 900)},
    "icon": {},
    "svg": {},
}
LAYER_SHOWS = ("text", "value", "name", "state")
LAYER_ANIMATIONS = ("pulse", "spin", "blink", "float")
# effects of a part: a movement is one of LAYER_ANIMATIONS, a background one of SLIDER_ANIMATION_PRESETS
FILL_EFFECTS = ("stripes", "shine", "wave", "glow")
EFFECTS_MAX = 3
# the parts of each module that take a fill effect, and those that take an animated background
FILL_EFFECT_PARTS = {
    "slider": ("fill",), "gauge": ("arc",), "bar": ("fill",), "graphs": ("line", "area"), "separator": ("line",),
    "light": ("brightness_fill",),
}
BACKGROUND_EFFECT_PARTS = {
    "button": ("background",), "gauge": ("arc",), "bar": ("track", "fill"), "graphs": ("area",),
    "clock": ("background",), "weather": ("background",), "forecast": ("background",),
    "light": ("background",),
}
BACKGROUND_KEYS = frozenset(
    {"color", "background", "border_width", "border_color", "radius", "shadow", "opacity"}
)
PLAY_MODES = ("always", "on", "above", "below", "change")
MAX_LAYERS = 20
LAYER_SVG_MAX_BYTES = 32 * 1024
LAYERS_SVG_MAX_BYTES = 32 * 1024
LAYER_TEXT_MAX_CHARS = 80  # UTF-16 units, as are the other two
LAYER_STATES_MAX = 10
LAYER_STATE_MAX_CHARS = 64
PART_FONT_MAX_CHARS = 200
LAYER_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,39}\Z")
SLIDER_ANIMATIONS_MAX = 4
SLIDER_ANIMATION_TEXT_CHARS = 64  # UTF-16 units, as JavaScript counts them
SLIDER_ANIMATION_AMOUNT_MAX = 100_000  # intensity and strength, on both sides of zero
SLIDER_ANIMATION_PRESETS = frozenset(
    {
        "aurora", "lava-lamp", "plasma-gradient", "gradient-flow", "color-cycle-bg", "starfield", "meteor-shower",
        "bokeh", "matrix-rain", "smoke", "clouds-drift", "water-ripple", "fireworks",
    }
)
# Same pattern as magic-card src/contracts/theme-catalogue.ts THEME_VAR_RE. \Z, not $: "$" also matches before a trailing newline.
THEME_VAR_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,99}\Z")
THEME_MODES = frozenset({"light", "dark"})

SVG_ELEMENTS = frozenset(
    {
        "svg", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon",
        "defs", "lineargradient", "radialgradient", "stop", "clippath", "mask", "title",
    }
)
ATTR_DENY_RE = re.compile(r"\s(on[a-z]+|style|href|xlink:href)\s*=", re.IGNORECASE)
TEXT_DENY = ("javascript:", "<!entity", "<!doctype", "<?", "<![cdata[")
PATH_RE = re.compile(r"^[MmZzLlHhVvCcSsQqTtAa0-9eE.,+\- \n]*$")
SHAPE_KEYS = frozenset({"corner", "corner_type", "corners", "smoothing", "points", "padding"})

ERR_INVALID_FORMAT = "invalid_format"
ERR_NOT_FOUND = "not_found"
ERR_CONFLICT = "conflict"
ERR_LIBRARY_FULL = "library_full"
ERR_NOT_LOADED = "not_loaded"
ERR_SAVE_FAILED = "save_failed"

Kind = Literal["icons", "shapes", "theme_presets", "sliders", "designs"]


class IconSummary(TypedDict):
    id: str
    name: str
    keywords: NotRequired[list[str]]
    updated_at: str


class SavedIcon(TypedDict):
    id: str
    name: str
    author: NotRequired[str]
    description: NotRequired[str]
    keywords: NotRequired[list[str]]
    svg: str
    path: str
    secondary_path: NotRequired[str]
    view_box: str
    created_at: str
    updated_at: str


class SavedShape(TypedDict):
    id: str
    name: str
    author: NotRequired[str]
    description: NotRequired[str]
    shape: dict
    created_at: str
    updated_at: str


class SavedThemePreset(TypedDict):
    id: str
    name: str
    author: NotRequired[str]
    description: NotRequired[str]
    doc: dict
    created_at: str
    updated_at: str


class SliderSummary(TypedDict):
    id: str
    name: str
    author: NotRequired[str]
    description: NotRequired[str]
    values: dict
    parts: list[Literal["track", "fill", "handle"]]
    created_at: str
    updated_at: str


class SavedSlider(TypedDict):
    id: str
    name: str
    author: NotRequired[str]
    description: NotRequired[str]
    values: dict
    drawings: NotRequired[dict]
    created_at: str
    updated_at: str


class SavedDesign(TypedDict):
    id: str
    name: str
    module: Literal["button", "gauge"]
    author: NotRequired[str]
    description: NotRequired[str]
    values: dict
    created_at: str
    updated_at: str
