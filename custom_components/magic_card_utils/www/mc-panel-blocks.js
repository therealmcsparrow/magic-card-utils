// Shared building blocks of the Magic Card Utils panel: the toolbar every tab shares, the item card and its grid, the
// item actions menu, skeleton placeholders, lazily mounted previews and the success toast. Plain JS, no build step.
//
// Everything here takes resolved strings and callbacks (the panel owns the i18n calls and their literal keys;
// nothing here translates). The pure helpers (menuKeyTarget, menuPlacement, toolbarItems, toolbarLayout,
// previewsToEvict) carry the logic so it can be unit tested without a DOM.
import { html, css } from "./lit-core.min.js";

const nothing = "";

// ---------------------------------------------------------------------------------------------------------------
// Pure helpers
// ---------------------------------------------------------------------------------------------------------------

/**
 * Where a key moves inside an open menu. Disabled items stay focusable (they are aria-disabled), so they count.
 * Returns { type: "focus", index } to move focus, { type: "close" } for Escape, or null when the key is not ours.
 */
export function menuKeyTarget(key, index, count) {
  if (!(count > 0)) return key === "Escape" ? { type: "close" } : null;
  const at = Number.isInteger(index) && index >= 0 && index < count ? index : -1;
  switch (key) {
    case "ArrowDown":
      return { type: "focus", index: at < 0 ? 0 : (at + 1) % count };
    case "ArrowUp":
      return { type: "focus", index: at < 0 ? count - 1 : (at - 1 + count) % count };
    case "Home":
      return { type: "focus", index: 0 };
    case "End":
      return { type: "focus", index: count - 1 };
    case "Escape":
      return { type: "close" };
    default:
      return null;
  }
}

/**
 * The fixed position of a menu next to its opener. The menu lines up with the end edge of the opener (right in
 * LTR, left in RTL), drops below it, flips above it when it would not fit, and always stays inside the viewport.
 * `anchor` is a rect { left, right, top, bottom }, `menu` { width, height }, `viewport` { width, height }.
 */
export function menuPlacement(anchor, menu, viewport, rtl, gap = 4, margin = 8) {
  let left = rtl ? anchor.left : anchor.right - menu.width;
  const maxLeft = viewport.width - menu.width - margin;
  left = Math.max(margin, Math.min(left, Math.max(margin, maxLeft)));
  let top = anchor.bottom + gap;
  const below = viewport.height - anchor.bottom - gap - margin;
  const above = anchor.top - gap - margin;
  if (menu.height > below && above > below) top = anchor.top - gap - menu.height;
  top = Math.max(margin, Math.min(top, Math.max(margin, viewport.height - menu.height - margin)));
  return { left: Math.round(left), top: Math.round(top) };
}

/** The toolbar's items in DOM order: search, count, spacer, the secondary buttons, then the primary button last. */
export function toolbarItems(toolbar) {
  const items = [{ kind: "search" }, { kind: "count" }, { kind: "spacer" }];
  for (const b of toolbar.secondary || []) items.push({ kind: "secondary", button: b });
  if (toolbar.primary) items.push({ kind: "primary", button: toolbar.primary });
  return items;
}

const TOOLBAR_WRAP_BELOW = 640;

/** How the toolbar lays out at a width in px: narrow wraps with the search on row 1 and the buttons on row 2. */
export function toolbarLayout(width) {
  const wrap = width < TOOLBAR_WRAP_BELOW;
  return { wrap, rows: wrap ? [["search", "count"], ["spacer", "secondary", "primary"]] : [["search", "count", "spacer", "secondary", "primary"]] };
}

/**
 * Which previews to unmount so that no more than `cap` stay mounted. `order` lists the mounted items oldest first,
 * `visible` is the Set of those on screen; items on screen are never evicted.
 */
export function previewsToEvict(order, visible, cap) {
  const evict = [];
  let over = order.length - cap;
  for (const item of order) {
    if (over <= 0) break;
    if (visible.has(item)) continue;
    evict.push(item);
    over -= 1;
  }
  return evict;
}

/** An id that is safe in an `aria-labelledby` / `aria-describedby` list (no spaces) for any item name. */
export function domId(prefix, value) {
  return `${prefix}-${encodeURIComponent(String(value)).replace(/%/g, "_")}`;
}

/** The first of `candidates` that can take focus (connected), else null; used to fall back from a vanished opener. */
export function firstFocusable(candidates) {
  for (const c of candidates || []) if (c && c.isConnected !== false && typeof c.focus === "function") return c;
  return null;
}

/** Shows a success toast through Home Assistant's own notification system. */
export function notify(host, message) {
  if (!host || typeof host.dispatchEvent !== "function" || !message) return false;
  host.dispatchEvent(new CustomEvent("hass-notification", { detail: { message }, bubbles: true, composed: true }));
  return true;
}

// ---------------------------------------------------------------------------------------------------------------
// Toolbar
// ---------------------------------------------------------------------------------------------------------------

const btnIcon = (b) => (b.icon ? html`<ha-icon icon=${b.icon}></ha-icon>` : nothing);

/**
 * The toolbar every tab shares. `t`:
 *   searchId, search: { value, label, placeholder, onInput }, count: string,
 *   secondary: [{ label, icon?, disabled?, onClick }], primary: { label, icon?, onClick }, extra?: template
 * The search has an accessible name and no visible label; the count is a polite live region.
 */
export function renderToolbar(t) {
  return html`<div class="mc-toolbar" role="group" aria-label=${t.label || ""}>
    ${toolbarItems(t).map((item) => {
      if (item.kind === "search") {
        return html`<div class="mc-search">
          <ha-icon icon="mdi:magnify" aria-hidden="true"></ha-icon>
          <input id=${t.searchId || "mc-search"} class="input" type="search" .value=${t.search.value}
            aria-label=${t.search.label} placeholder=${t.search.placeholder || t.search.label}
            @input=${(e) => t.search.onInput(e.target.value)} />
        </div>`;
      }
      if (item.kind === "count") return html`<span class="mc-count" role="status" aria-live="polite">${t.count}</span>`;
      if (item.kind === "spacer") return html`<span class="mc-spacer"></span>`;
      const b = item.button;
      return html`<button type="button" class="btn ${item.kind === "primary" ? "btn-primary" : "btn-secondary"}"
        data-role=${item.kind} ?disabled=${!!b.disabled} @click=${b.onClick}>${btnIcon(b)}${b.label}</button>`;
    })}
    ${t.extra || nothing}
  </div>`;
}

// ---------------------------------------------------------------------------------------------------------------
// Item actions menu
// ---------------------------------------------------------------------------------------------------------------

/**
 * Owns which item menu is open. The panel keeps one controller, passes it to renderActionsMenu, calls afterRender()
 * from updated() and close() when it disconnects. Opening focuses the first item; Escape and a pick return focus
 * to the opener; a click outside, a scroll or a resize closes it.
 */
export class ActionMenuController {
  constructor(host, getRoot) {
    this.host = host; // the LitElement (requestUpdate, direction)
    this.getRoot = getRoot || (() => host.shadowRoot);
    this.openId = null;
    this.opener = null;
    this._placed = false;
    this._outside = (e) => {
      const path = typeof e.composedPath === "function" ? e.composedPath() : [];
      if (this.opener && path.includes(this.opener)) return;
      if (path.some((n) => n && n.classList && n.classList.contains("mc-menu"))) return;
      this.close(false);
    };
    this._dismiss = () => this.close(false);
  }

  isOpen(id) {
    return this.openId === id;
  }

  toggle(id, opener) {
    if (this.openId === id) return this.close(true);
    this.close(false);
    this.openId = id;
    this.opener = opener || null;
    this._placed = false;
    document.addEventListener("click", this._outside, true);
    window.addEventListener("resize", this._dismiss);
    window.addEventListener("scroll", this._dismiss, true);
    this.host.requestUpdate();
  }

  close(restoreFocus) {
    if (this.openId == null) return;
    const opener = this.opener;
    this.openId = null;
    this.opener = null;
    this._placed = false;
    document.removeEventListener("click", this._outside, true);
    window.removeEventListener("resize", this._dismiss);
    window.removeEventListener("scroll", this._dismiss, true);
    this.host.requestUpdate();
    if (restoreFocus && opener && typeof opener.focus === "function") opener.focus();
  }

  /** The opener: ArrowDown and ArrowUp open the menu like a click does. */
  onOpenerKeydown(e, id) {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      if (!this.isOpen(id)) this.toggle(id, e.currentTarget);
    }
  }

  onMenuKeydown(e) {
    const items = Array.from(e.currentTarget.querySelectorAll('[role="menuitem"]'));
    if (e.key === "Tab") return this.close(false);
    const target = menuKeyTarget(e.key, items.indexOf(e.target), items.length);
    if (!target) return;
    e.preventDefault();
    e.stopPropagation();
    if (target.type === "close") return this.close(true);
    items[target.index].focus();
  }

  /** Places the open menu next to its opener and moves focus into it, once per opening. */
  afterRender() {
    if (this.openId == null) return;
    const root = this.getRoot();
    const menu = root && Array.from(root.querySelectorAll(".mc-menu")).find((m) => m.dataset.menuId === this.openId);
    // The card the menu belongs to is gone (deleted, filtered out, other tab): close it.
    if (root && !menu) return this.close(false);
    if (this._placed || !menu || !this.opener) return;
    this._placed = true;
    const a = this.opener.getBoundingClientRect();
    const m = menu.getBoundingClientRect();
    const rtl = getComputedStyle(menu).direction === "rtl";
    const p = menuPlacement(a, { width: m.width, height: m.height }, { width: window.innerWidth, height: window.innerHeight }, rtl);
    menu.style.left = `${p.left}px`;
    menu.style.top = `${p.top}px`;
    menu.setAttribute("data-placed", "");
    const first = menu.querySelector('[role="menuitem"]');
    if (first) first.focus();
  }
}

// Three dots, inline so it does not depend on the icon set being loaded (mdi:dots-horizontal).
const MORE_GLYPH = html`<svg class="mc-more-glyph" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M16,12A2,2 0 0,1 18,10A2,2 0 0,1 20,12A2,2 0 0,1 18,14A2,2 0 0,1 16,12M10,12A2,2 0 0,1 12,10A2,2 0 0,1 14,12A2,2 0 0,1 12,14A2,2 0 0,1 10,12M4,12A2,2 0 0,1 6,10A2,2 0 0,1 8,12A2,2 0 0,1 6,14A2,2 0 0,1 4,12Z"></path></svg>`;

/**
 * The "⋯" button and its menu. `m`: { id, label, items: [{ id, label, onSelect, disabled?, reason?, danger? }] }.
 * A disabled item stays focusable, is aria-disabled and exposes its reason as its description.
 */
export function renderActionsMenu(m, ctl) {
  const open = ctl.isOpen(m.id);
  return html`<span class="mc-menu-wrap">
    <button type="button" class="icon-btn sm mc-more" aria-haspopup="menu" aria-expanded=${open ? "true" : "false"}
      aria-label=${m.label} @click=${(e) => ctl.toggle(m.id, e.currentTarget)}
      @keydown=${(e) => ctl.onOpenerKeydown(e, m.id)}>${MORE_GLYPH}</button>
    ${open
      ? html`<div class="mc-menu" role="menu" aria-label=${m.label} data-menu-id=${m.id} @keydown=${(e) => ctl.onMenuKeydown(e)}>
          ${m.items.map((it) => {
            const descId = it.disabled && it.reason ? domId("mc-why", `${m.id}-${it.id}`) : "";
            // The reason sits beside the item, not inside it, so the item's name stays its label and the reason is read once.
            const pick = () => {
              if (it.disabled) return;
              ctl.close(true);
              it.onSelect();
            };
            const cls = `mc-menu-item ${it.danger ? "danger" : ""}`;
            // Two templates: an empty aria-describedby attribute must not be rendered.
            return descId
              ? html`<button type="button" role="menuitem" tabindex="-1" class=${cls} data-item=${it.id}
                  aria-disabled=${it.disabled ? "true" : "false"} aria-describedby=${descId} @click=${pick}>${it.label}</button><span class="vh" id=${descId}>${it.reason}</span>`
              : html`<button type="button" role="menuitem" tabindex="-1" class=${cls} data-item=${it.id}
                  aria-disabled=${it.disabled ? "true" : "false"} @click=${pick}>${it.label}</button>`;
          })}
        </div>`
      : nothing}
  </span>`;
}

// ---------------------------------------------------------------------------------------------------------------
// Cards
// ---------------------------------------------------------------------------------------------------------------

// A check mark for the selected state, so the selection does not depend on colour alone.
export const SEL_CHECK = html`<svg viewBox="0 0 24 24" width="16" height="16" focusable="false" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" d="M5 12.5l4.5 4.5L19 7.5"></path></svg>`;

/**
 * An item card. `c`:
 *   id, name, sub, selected, selectedLabel (hidden text for a selected card), picked, previewKey, placeholder (text for a preview that cannot show), icon (mdi icon
 *   shown above the placeholder), preview (a template that replaces the live preview, such as theme swatches),
 *   check: { label, checked, onChange } | null,
 *   buttons: [{ id, label, ariaLabel, primary?, onClick }] (the visible actions, primary first),
 *   menu: { id, label, items } | null,
 *   onSelect(), onActivate()  (click selects; double-click or Enter on the card activates)
 * Clicks on the checkbox and the action buttons never select.
 */
export function renderCard(c, ctl) {
  const own = (e) => !e.target.closest(".mc-card-check, .mc-card-actions, .mc-card-preview-wrap a");
  const nameId = domId("mc-card-name", c.id);
  const selId = domId("mc-card-sel", c.id);
  // A listitem cannot carry aria-selected, and aria-current means "the current page"; so the name comes from the title
  // and a selected card adds a hidden "Selected" as its description.
  const onClick = (e) => own(e) && c.onSelect(e);
  const onDbl = (e) => own(e) && c.onActivate(e);
  const onKey = (e) => {
    if (e.target !== e.currentTarget) return;
    if (e.key === "Enter") {
      e.preventDefault();
      c.onActivate(e);
    } else if (e.key === " ") {
      e.preventDefault();
      c.onSelect(e);
    }
  };
  const cls = `mc-card ${c.selected ? "selected" : ""} ${c.picked ? "picked" : ""}`;
  const body = html`
    <div class="mc-card-preview-wrap">
      ${c.preview
        ? html`<div class="mc-card-art" aria-hidden="true">${c.preview}</div>`
        : html`<div class="mc-card-preview" data-preview=${c.previewKey || c.id} inert></div>
      <div class="mc-card-ph" aria-hidden="true">${c.icon ? html`<ha-icon icon=${c.icon}></ha-icon>` : nothing}${c.placeholder ? html`<span>${c.placeholder}</span>` : nothing}</div>`}
      ${c.check
        ? html`<label class="mc-card-check"><input type="checkbox" class="check" aria-label=${c.check.label}
            .checked=${!!c.check.checked} @change=${(e) => c.check.onChange(e.target.checked)} /></label>`
        : nothing}
      ${c.selected ? html`<span class="mc-sel-mark" aria-hidden="true">${SEL_CHECK}</span>` : nothing}
    </div>
    <div class="mc-card-text">
      <b class="mc-card-name" id=${nameId} title=${c.name}><bdi>${c.name}</bdi></b>${c.selected && c.selectedLabel ? html`<span class="vh" id=${selId}>${c.selectedLabel}</span>` : nothing}
      <small class="mc-card-sub">${c.sub}</small>
    </div>
    <div class="mc-card-actions">
      ${(c.buttons || []).map(
        (b) => html`<button type="button" class="btn btn-sm ${b.primary ? "btn-primary" : "btn-secondary"}" data-action=${b.id}
          aria-label=${b.ariaLabel || b.label} @click=${b.onClick}>${b.label}</button>`
      )}
      ${c.menu ? renderActionsMenu(c.menu, ctl) : nothing}
    </div>`;
  // Two templates: an empty aria-describedby attribute must not be rendered.
  return c.selected && c.selectedLabel
    ? html`<div class=${cls} role="listitem" tabindex="0" data-card=${c.id} aria-labelledby=${nameId} aria-describedby=${selId}
        @click=${onClick} @dblclick=${onDbl} @keydown=${onKey}>${body}</div>`
    : html`<div class=${cls} role="listitem" tabindex="0" data-card=${c.id} aria-labelledby=${nameId}
        @click=${onClick} @dblclick=${onDbl} @keydown=${onKey}>${body}</div>`;
}

/** The responsive grid of cards. */
export function renderCardGrid(cards, ctl, label) {
  return html`<div class="mc-card-grid" role="list" aria-label=${label || ""}>${cards.map((c) => renderCard(c, ctl))}</div>`;
}

/** Skeleton cards for a list that is still loading. The region is aria-busy and the label is for assistive tech. */
export function renderSkeletonGrid(count, label) {
  const n = Math.max(1, Math.min(12, count || 6));
  return html`<div class="mc-card-grid mc-skel-grid" role="status" aria-busy="true" aria-label=${label}>
    <span class="vh">${label}</span>
    ${Array.from({ length: n }, () => html`<div class="mc-card mc-skel" aria-hidden="true">
      <div class="mc-skel-block mc-skel-preview"></div>
      <div class="mc-skel-block mc-skel-line"></div>
      <div class="mc-skel-block mc-skel-line short"></div>
    </div>`)}
  </div>`;
}

/** Skeleton rows for a table that is still loading. */
export function renderSkeletonRows(count, label) {
  const n = Math.max(1, Math.min(12, count || 6));
  return html`<div class="mc-skel-rows" role="status" aria-busy="true" aria-label=${label}>
    <span class="vh">${label}</span>
    ${Array.from({ length: n }, () => html`<div class="mc-skel-row" aria-hidden="true">
      <div class="mc-skel-block mc-skel-line"></div>
    </div>`)}
  </div>`;
}

// ---------------------------------------------------------------------------------------------------------------
// Theme colours
// ---------------------------------------------------------------------------------------------------------------

const NAMED_COLOURS = new Set(
  ("aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue blueviolet brown burlywood cadetblue " +
    "chartreuse chocolate coral cornflowerblue cornsilk crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey " +
    "darkkhaki darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen darkslateblue darkslategray " +
    "darkslategrey darkturquoise darkviolet deeppink deepskyblue dimgray dimgrey dodgerblue firebrick floralwhite forestgreen " +
    "fuchsia gainsboro ghostwhite gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki " +
    "lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan lightgoldenrodyellow lightgray lightgreen " +
    "lightgrey lightpink lightsalmon lightseagreen lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime " +
    "limegreen linen magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen mediumslateblue " +
    "mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream mistyrose moccasin navajowhite navy oldlace olive " +
    "olivedrab orange orangered orchid palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum " +
    "powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown seagreen seashell sienna silver " +
    "skyblue slateblue slategray slategrey snow springgreen steelblue tan teal thistle tomato transparent turquoise violet " +
    "wheat white whitesmoke yellow yellowgreen").split(" ")
);
const NUM = "[+-]?(?:\\d+\\.?\\d*|\\.\\d+)";
const NUM_UNIT = `${NUM}(?:%|deg)?`;
const FN_COMMA = new RegExp(`^(?:rgb|hsl)a?\\(\\s*${NUM_UNIT}\\s*,\\s*${NUM_UNIT}\\s*,\\s*${NUM_UNIT}\\s*(?:,\\s*${NUM_UNIT}\\s*)?\\)$`, "i");
const FN_SPACE = new RegExp(`^(?:rgb|hsl)a?\\(\\s*${NUM_UNIT}\\s+${NUM_UNIT}\\s+${NUM_UNIT}\\s*(?:/\\s*${NUM_UNIT}\\s*)?\\)$`, "i");
const HEX = /^#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/i;

/**
 * A theme value as a colour, or null. Only a plain colour passes: hex, rgb()/hsl() with numbers, or a named colour.
 * var(), url(), expression(), calc(), a second declaration, an escape or anything that is not a short string is refused,
 * so the result is safe to put into a style attribute.
 */
export function safeColour(value) {
  if (typeof value !== "string") return null;
  const v = value.trim();
  if (!v || v.length > 64) return null;
  if (HEX.test(v) || FN_COMMA.test(v) || FN_SPACE.test(v)) return v;
  if (/^[a-z]+$/i.test(v) && NAMED_COLOURS.has(v.toLowerCase())) return v;
  return null;
}

const SWATCH_KEYS = [
  "primary-background-color",
  "card-background-color",
  "primary-color",
  "accent-color",
  "primary-text-color",
  "secondary-text-color",
];

/** The swatches of a loaded theme for one mode: [{ key, colour }], only validated colours, in a stable order. */
export function themeSwatches(theme, dark) {
  if (!theme || typeof theme !== "object") return [];
  const modes = theme.modes && typeof theme.modes === "object" ? theme.modes : {};
  const mode = modes[dark ? "dark" : "light"];
  const over = mode && typeof mode === "object" ? mode : {};
  const out = [];
  for (const key of SWATCH_KEYS) {
    const colour = safeColour(Object.prototype.hasOwnProperty.call(over, key) ? over[key] : theme[key]);
    if (colour) out.push({ key, colour });
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------------------
// Lazy previews
// ---------------------------------------------------------------------------------------------------------------

/**
 * Mounts the live preview of a card only while it is near the screen. Hosts are `.mc-card-preview[data-preview]`
 * elements; the panel supplies mount(host, key) (may be async) and unmount(host). At most `cap` stay mounted: the
 * least recently shown ones off screen are torn down first. Without IntersectionObserver the first `cap` mount.
 */
export class LazyPreviews {
  constructor({ mount, unmount, cap = 12, observer } = {}) {
    this._mount = mount;
    this._unmount = unmount;
    this.cap = cap;
    this._IO = observer !== undefined ? observer : typeof IntersectionObserver === "function" ? IntersectionObserver : null;
    this._io = null;
    this._seen = new Set();
    this._visible = new Set();
    this._mounted = new Map();
    this._order = [];
  }

  isMounted(host, key) {
    return this._mounted.get(host) === key;
  }

  /** A preview that could not be built: it is tried again when it next comes on screen. */
  release(host, key) {
    if (this.isMounted(host, key)) this._drop(host);
  }

  /** Calls fn(host, key) for every host that has a preview mounted (to hand it a newer `hass`). */
  forEachMounted(fn) {
    for (const [host, key] of this._mounted) fn(host, key);
  }

  /** Call after each render: observes new hosts and re-mounts those whose card changed. */
  sync(root) {
    const hosts = root ? Array.from(root.querySelectorAll(".mc-card-preview[data-preview]")) : [];
    const live = new Set(hosts);
    for (const h of Array.from(this._seen)) {
      if (live.has(h)) continue;
      this._forget(h);
    }
    if (!this._io && this._IO) this._io = new this._IO((entries) => this._onIntersect(entries), { rootMargin: "200px" });
    for (const h of hosts) {
      const key = h.getAttribute("data-preview");
      if (!this._seen.has(h)) {
        this._seen.add(h);
        if (this._io) this._io.observe(h);
        else if (this._order.length < this.cap) this._show(h);
      } else if (this._mounted.has(h) && this._mounted.get(h) !== key) {
        this._drop(h);
        if (this._visible.has(h) || !this._io) this._show(h);
      }
    }
  }

  disconnect() {
    if (this._io) this._io.disconnect();
    this._io = null;
    for (const h of Array.from(this._mounted.keys())) this._drop(h);
    this._seen.clear();
    this._visible.clear();
  }

  _onIntersect(entries) {
    for (const e of entries) {
      if (e.isIntersecting) {
        this._visible.add(e.target);
        this._show(e.target);
      } else this._visible.delete(e.target);
    }
  }

  _show(host) {
    const key = host.getAttribute("data-preview");
    if (this._mounted.get(host) === key) return this._touch(host);
    this._mounted.set(host, key);
    this._touch(host);
    for (const old of previewsToEvict(this._order, this._visible, this.cap)) this._drop(old);
    this._mount(host, key);
  }

  _touch(host) {
    this._order = this._order.filter((h) => h !== host);
    this._order.push(host);
  }

  _drop(host) {
    this._mounted.delete(host);
    this._order = this._order.filter((h) => h !== host);
    this._unmount(host);
  }

  _forget(host) {
    if (this._io) this._io.unobserve(host);
    this._seen.delete(host);
    this._visible.delete(host);
    if (this._mounted.has(host)) this._drop(host);
  }
}

// ---------------------------------------------------------------------------------------------------------------
// Styles
// ---------------------------------------------------------------------------------------------------------------

export const blocksStyles = css`
  .mc-toolbar {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: var(--bp-s2) var(--bp-s3);
  }
  .mc-search {
    position: relative;
    flex: 1 1 240px;
    max-width: 360px;
    min-width: 0;
  }
  .mc-search ha-icon {
    position: absolute;
    left: var(--bp-s3);
    top: 50%;
    transform: translateY(-50%);
    --mdc-icon-size: 20px;
    color: var(--bp-mute);
    pointer-events: none;
  }
  @supports (inset-inline-start: 0) {
    .mc-search ha-icon {
      left: auto;
      inset-inline-start: var(--bp-s3);
    }
  }
  .mc-search input {
    width: 100%;
    box-sizing: border-box;
    padding-inline-start: 40px;
    border-radius: var(--bp-r-ctl);
  }
  .mc-count {
    color: var(--bp-mute);
    font-size: 0.875rem;
    white-space: nowrap;
  }
  .mc-spacer {
    flex: 1 1 0;
  }
  .mc-toolbar button {
    border-radius: var(--bp-r-ctl);
  }
  :host([data-narrow="true"]) .mc-search {
    flex: 1 1 100%;
    max-width: none;
  }
  :host([data-narrow="true"]) .mc-count {
    order: 2;
  }
  :host([data-narrow="true"]) .mc-spacer {
    flex: 1 1 0;
  }
  .mc-card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(calc(240px * var(--z, 1)), 1fr));
    gap: var(--bp-s4);
    align-content: start;
    grid-auto-rows: max-content;
  }
  .content > .mc-card-grid {
    flex: 1 1 auto;
    min-height: 160px;
    padding: 6px;
    padding-bottom: calc(6px + var(--mcu-list-pad, 0px));
    overflow-y: auto;
  }
  .mc-card {
    position: relative;
    display: flex;
    flex-direction: column;
    gap: var(--bp-s2);
    min-width: 0;
    padding: var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-card);
    background: var(--bp-sheet);
    color: var(--bp-ink);
    cursor: pointer;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .mc-card:hover {
    border-color: var(--bp-acc);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
  }
  /* On the tint the muted sub-text drops under 4.5:1, so it switches to the full text colour. */
  .mc-card:hover .mc-card-sub,
  .mc-card.selected .mc-card-sub {
    color: var(--bp-ink);
  }
  /* Selected: a 2px border (border plus ring), a check mark in the preview corner and a heavier name; colour is never the only cue. */
  .mc-card.selected {
    border-color: var(--bp-sel);
    box-shadow: 0 0 0 1px var(--bp-sel);
  }
  .mc-card.selected .mc-card-name {
    font-weight: 700;
  }
  .mc-sel-mark {
    position: absolute;
    top: var(--bp-s1);
    right: var(--bp-s1);
    display: grid;
    place-items: center;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: var(--bp-sel);
    color: var(--bp-sheet);
  }
  .mc-sel-mark svg {
    display: block;
  }
  @supports (inset-inline-end: 0) {
    .mc-sel-mark {
      right: auto;
      inset-inline-end: var(--bp-s1);
    }
  }
  .mc-card:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-card button:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-more:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-menu-item:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: -2px;
  }
  .mc-card-preview-wrap {
    position: relative;
    display: grid;
    place-items: center;
    height: calc(140px * var(--z, 1));
    overflow: hidden;
    border-radius: var(--bp-r-ctl);
    background: var(--bp-bg);
  }
  .mc-card-preview {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    display: grid;
    place-items: center;
    overflow: hidden;
    pointer-events: none;
  }
  .mc-card-preview > * {
    max-width: 100%;
    max-height: 100%;
    pointer-events: none;
  }
  .mc-card-ph {
    padding: var(--bp-s2);
    color: var(--bp-mute);
    font-size: 0.8125rem;
    text-align: center;
  }
  .mc-card-preview:not(:empty) + .mc-card-ph {
    display: none;
  }
  .mc-card-check {
    position: absolute;
    top: var(--bp-s1);
    left: var(--bp-s1);
    display: grid;
    place-items: center;
    width: 32px;
    height: 32px;
    border-radius: var(--bp-r-ctl);
    background: var(--bp-sheet);
    cursor: pointer;
  }
  @supports (inset-inline-start: 0) {
    .mc-card-check {
      left: auto;
      inset-inline-start: var(--bp-s1);
    }
  }
  .mc-card-text {
    display: grid;
    gap: var(--bp-s1);
    min-width: 0;
  }
  .mc-card-name {
    overflow: hidden;
    font-size: 1rem;
    font-weight: 500;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .mc-card-sub {
    display: -webkit-box;
    overflow: hidden;
    color: var(--bp-mute);
    font-size: 0.8125rem;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 2;
  }
  .mc-card-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: var(--bp-s2);
    margin-block-start: auto;
  }
  .mc-card-actions button {
    border-radius: var(--bp-r-ctl);
  }
  .mc-menu-wrap {
    margin-inline-start: auto;
  }
  .mc-menu-wrap .mc-more {
    display: inline-grid;
    place-items: center;
    width: 32px;
    height: 32px;
    padding: 0;
  }
  .mc-more-glyph {
    display: block;
    flex: none;
  }
  @media (pointer: coarse) {
    .mc-menu-wrap .mc-more {
      width: 44px;
      height: 44px;
    }
  }
  :host([data-narrow="true"]) .mc-menu-wrap .mc-more {
    width: 44px;
    height: 44px;
  }
  .mc-card-art {
    position: absolute;
    top: 0;
    right: 0;
    bottom: 0;
    left: 0;
    display: flex;
    overflow: hidden;
  }
  .mc-swatches {
    display: flex;
    flex: 1;
    min-width: 0;
  }
  .mc-swatch {
    flex: 1 1 0;
    min-width: 0;
    box-shadow: inset 0 0 0 1px var(--bp-hair2);
  }
  .mc-swatch.is-bg {
    flex-grow: 3;
  }
  .mc-card-ph {
    display: grid;
    justify-items: center;
    gap: var(--bp-s1);
  }
  .mc-card-ph ha-icon {
    --mdc-icon-size: 32px;
    color: var(--bp-mute);
  }
  .mc-table {
    display: grid;
    gap: var(--bp-s2);
    align-content: start;
    grid-auto-rows: max-content;
  }
  .content > .mc-table {
    flex: 1 1 auto;
    min-height: 160px;
    padding: 6px;
    padding-bottom: calc(6px + var(--mcu-list-pad, 0px));
    overflow-y: auto;
  }
  .mc-table-head,
  .mc-table-row {
    display: grid;
    grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr) minmax(0, 1fr) 96px 112px;
    align-items: center;
    gap: var(--bp-s3);
  }
  .mc-table-head {
    position: sticky;
    top: 0;
    z-index: 1;
    /* The rows have a 1px border and var(--bp-s3) padding: start the header text at the same x as the row text. */
    padding: 0 calc(var(--bp-s3) + 1px);
    background: var(--bp-bg);
    color: var(--bp-mute);
    font-size: 0.8125rem;
  }
  .mc-table-head .mc-sort {
    max-width: 100%;
    min-height: 36px;
    padding: 0 var(--bp-s1);
    margin-inline-start: calc(-1 * var(--bp-s1));
    border: 0;
    border-radius: var(--bp-s1);
    background: none;
    color: inherit;
    font: inherit;
    text-align: start;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    cursor: pointer;
  }
  .mc-table-head .mc-sort:hover,
  .mc-table-head [aria-sort="ascending"] .mc-sort,
  .mc-table-head [aria-sort="descending"] .mc-sort {
    color: var(--bp-ink);
  }
  .mc-table-head .mc-sort:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-table-row:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-table-row button:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-table-row {
    min-height: calc(56px * var(--z, 1));
    padding: var(--bp-s2) var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-card);
    background: var(--bp-sheet);
    color: var(--bp-ink);
    cursor: pointer;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .mc-table-row:hover {
    border-color: var(--bp-acc);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
  }
  .mc-table-row.selected {
    border-color: var(--bp-sel);
    box-shadow: 0 0 0 1px var(--bp-sel);
  }
  .mc-table-row.selected [role="cell"] {
    color: var(--bp-ink);
  }
  .mc-table-row.selected [role="cell"].mc-cell-name {
    font-weight: 700;
  }
  .mc-table-row.selected .mc-cell-name::before {
    content: "";
    display: inline-block;
    width: 0.3em;
    height: 0.6em;
    margin-inline-end: 0.5em;
    border: solid currentColor;
    border-width: 0 3px 3px 0;
    transform: translateY(-0.1em) rotate(45deg);
  }
  .mc-table-row [role="cell"] {
    min-width: 0;
    overflow: hidden;
    color: var(--bp-mute);
    font-size: 0.875rem;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .mc-table-row [role="cell"].mc-cell-name {
    color: var(--bp-ink);
    font-size: 1rem;
    font-weight: 500;
  }
  .mc-table-row .mc-cell-action {
    overflow: visible;
  }
  .mc-table-row .mc-cell-action button {
    border-radius: var(--bp-r-ctl);
  }
  :host([data-narrow="true"]) .mc-table-head {
    display: flex;
    flex-wrap: wrap;
    padding: 0;
  }
  :host([data-narrow="true"]) .mc-table-head .mc-sort {
    margin-inline-start: 0;
  }
  :host([data-narrow="true"]) .mc-table-head .mc-head-action {
    display: none;
  }
  :host([data-narrow="true"]) .mc-table-row {
    grid-template-columns: minmax(0, 1fr) auto;
    gap: var(--bp-s1) var(--bp-s3);
  }
  :host([data-narrow="true"]) .mc-table-row .mc-cell-action {
    grid-column: 2;
    grid-row: 1 / span 4;
  }
  :host([data-narrow="true"]) .mc-table-row [role="cell"]:not(.mc-cell-action) {
    grid-column: 1;
  }
  .mc-skel-rows {
    display: grid;
    gap: var(--bp-s2);
  }
  .mc-skel-row {
    display: grid;
    align-items: center;
    min-height: 56px;
    padding: var(--bp-s2) var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-card);
    background: var(--bp-sheet);
  }
  .mc-menu {
    position: fixed;
    left: 0;
    top: 0;
    z-index: 20;
    visibility: hidden;
    display: grid;
    min-width: 180px;
    padding: var(--bp-s1);
    border: 1px solid var(--bp-line);
    border-radius: var(--bp-r-ctl);
    background: var(--bp-sheet);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  }
  .mc-menu[data-placed] {
    visibility: visible;
  }
  .mc-menu-item {
    padding: var(--bp-s2) var(--bp-s3);
    border: 0;
    border-radius: var(--bp-s1);
    background: none;
    color: var(--bp-ink);
    font: inherit;
    text-align: start;
    cursor: pointer;
  }
  .mc-menu-item:hover {
    background: var(--bp-surf2);
  }
  .mc-menu-item:focus-visible {
    background: var(--bp-surf2);
  }
  .mc-menu-item.danger {
    color: var(--bp-warn-ink);
  }
  .mc-menu-item[aria-disabled="true"] {
    opacity: 0.6;
    cursor: not-allowed;
  }
  .mc-skel {
    cursor: default;
    pointer-events: none;
  }
  .mc-skel-block {
    border-radius: var(--bp-r-ctl);
    background: var(--bp-surf2);
    background-image: linear-gradient(90deg, transparent, var(--bp-hair2), transparent);
    background-size: 200% 100%;
    background-repeat: no-repeat;
    animation: mc-shimmer 1.4s ease-in-out infinite;
  }
  .mc-skel-preview {
    height: calc(140px * var(--z, 1));
  }
  .mc-skel-line {
    height: 14px;
  }
  .mc-skel-rows .mc-skel-line {
    width: 60%;
  }
  .mc-skel-line.short {
    width: 55%;
  }
  @keyframes mc-shimmer {
    from {
      background-position: 200% 0;
    }
    to {
      background-position: -200% 0;
    }
  }
  /* Forced colours (Windows high contrast): the system palette replaces ours, so selection, borders, disabled and focus
     are stated in system colours; the check mark and the heavier name keep the selection readable too. */
  @media (forced-colors: active) {
    .mc-card,
    .mc-table-row,
    .mc-menu {
      border-color: CanvasText;
    }
    .mc-card.selected,
    .mc-table-row.selected {
      outline: 2px solid Highlight;
      outline-offset: 1px;
      box-shadow: none;
    }
    .mc-sel-mark {
      background: Highlight;
      color: HighlightText;
      forced-color-adjust: none;
    }
    .mc-card:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-table-row:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-card button:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-more:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-menu-item:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-menu-item[aria-disabled="true"],
    .mc-table-row button:disabled {
      color: GrayText;
      opacity: 1;
    }
    .mc-card-ph,
    .mc-card-sub,
    .mc-count {
      color: CanvasText;
    }
  }
  @media (prefers-reduced-motion: reduce) {
    .mc-skel-block {
      animation: none;
      background-image: none;
    }
    .mc-card,
    .mc-table-row {
      transition: none;
    }
  }
  .mc-yaml {
    margin: 0;
    padding: var(--bp-s3);
    overflow: auto;
    max-height: 320px;
    border-radius: var(--bp-r-ctl);
    background: var(--bp-bg);
    font-family: var(--bp-mono);
    font-size: 0.8125rem;
    white-space: pre;
  }
`;
