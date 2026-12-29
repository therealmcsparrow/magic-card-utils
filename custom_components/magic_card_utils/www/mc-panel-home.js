// Pure logic and styles for the panel's Home start view and the Library chips (no strings: every text is
// passed in by magic_card_utils_panel.js, the only file that calls tr()). Tested in tests/panel_home.test.mjs.
import { css } from "./lit-core.min.js";

/** The tabs, in order. Home is first. */
export const TAB_IDS = ["home", "templates", "animations", "themes", "library", "forum-shot"];

/** The Library chips, in order. Each one narrows the hosted library view to exactly one kind; "designs" has a type to choose. */
export const LIBRARY_CHIPS = ["icons", "shapes", "images", "animation-presets", "theme-presets", "designs"];

/** The types in My designs, in order. Each is a chip value of its own (`?chip=buttons`), shown under the Designs chip. */
export const DESIGN_CHIPS = ["sliders", "buttons", "gauges", "bars", "graphs", "clocks", "weather", "forecasts", "separators", "lights"];

/** The chip of the row that a chip value belongs to. */
export const chipOfRow = (chip) => (DESIGN_CHIPS.includes(chip) ? "designs" : chip);

/** The chip the Library opens on, and the one an unknown or old chip value (such as "all") falls back to. */
export const DEFAULT_CHIP = "icons";

/** The most items "Recently changed" shows. */
export const RECENTS_LIMIT = 8;

const isTab = (v) => typeof v === "string" && TAB_IDS.includes(v);
const isChip = (v) => typeof v === "string" && v !== "designs" && (LIBRARY_CHIPS.includes(v) || DESIGN_CHIPS.includes(v));
/** The chip value to open: "designs" alone opens its first type, anything unknown the default. */
const chipFor = (v) => (isChip(v) ? v : v === "designs" ? DESIGN_CHIPS[0] : DEFAULT_CHIP);

/**
 * Old and new tab ids to the view they open: `{ tab, chip }` (`chip` only for the Library tab), or null for an id
 * that is not a tab. The Icons, Shapes and Images tabs became chips of the Library tab, and the old Library tab opens
 * on the Icons chip; the tab that was once called "editors" was the Icons tab. `chip` is the chip asked for next to the
 * id (the `chip` query value); it only counts for the Library tab.
 */
export function resolveTab(id, chip) {
  if (typeof id !== "string") return null;
  switch (id) {
    case "editors":
    case "icons":
      return { tab: "library", chip: "icons" };
    case "shapes":
      return { tab: "library", chip: "shapes" };
    case "images":
      return { tab: "library", chip: "images" };
    case "library":
      return { tab: "library", chip: chipFor(chip) };
    default:
      return isTab(id) ? { tab: id } : null;
  }
}

/** The view a page address asks for (`?tab=icons`, `?tab=library&chip=shapes`), or null when it asks for none. */
export function viewFromQuery(search) {
  try {
    const q = new URLSearchParams(typeof search === "string" ? search : "");
    return resolveTab(q.get("tab"), q.get("chip"));
  } catch (_err) {
    return null;
  }
}

/**
 * Where the panel lands. A deep link to an animation or a theme comes first, then a theme editor that is
 * still alive, then the tab in the address, then the tab that was open last; with none of those it is Home.
 * `last` is a `{ tab, chip }` or null. Returns `{ tab, chip }`.
 */
export function landingView({ animation, theme, themeKept, query, last } = {}) {
  if (animation) return { tab: "animations" };
  if (theme || themeKept) return { tab: "themes" };
  if (query && isTab(query.tab)) return query.tab === "library" ? { tab: "library", chip: chipFor(query.chip) } : { tab: query.tab };
  if (last && isTab(last.tab)) return last.tab === "library" ? { tab: "library", chip: chipFor(last.chip) } : { tab: last.tab };
  return { tab: "home" };
}

/**
 * The query values that make a view survive a reload: `{ tab, chip }` with null for what is not written.
 * Home is the default, so it writes nothing; the Library tab writes its chip unless it is the default (Icons).
 */
export function queryForView(tab, chip) {
  if (!isTab(tab) || tab === "home") return { tab: null, chip: null };
  return { tab, chip: tab === "library" && isChip(chip) && chip !== DEFAULT_CHIP ? chip : null };
}

/** The chip a key moves to (arrows wrap, Home and End go to the ends), or -1 when the key does not move it. */
export function chipKeyTarget(key, index, count) {
  if (!(count > 0)) return -1;
  if (key === "ArrowRight" || key === "ArrowDown") return (index + 1) % count;
  if (key === "ArrowLeft" || key === "ArrowUp") return (index - 1 + count) % count;
  if (key === "Home") return 0;
  if (key === "End") return count - 1;
  return -1;
}

/** A timestamp as milliseconds since the epoch: an ISO string, a Date or milliseconds; 0 when there is none. */
export function toMillis(v) {
  if (v instanceof Date) v = v.getTime();
  if (typeof v === "string" && v.trim()) v = Date.parse(v);
  return typeof v === "number" && Number.isFinite(v) && v > 0 ? v : 0;
}

/**
 * The items of "Recently changed": templates (`last_updated`), themes (`mtime`, in seconds) and animations (only
 * when the definition carries `updated_at`; the stored ones do not today), newest first, at most `limit`.
 * A kind or an item with no timestamp is left out. Returns `[{ kind, id, name, ts }]`.
 */
export function mergeRecents({ templates, themes, animations } = {}, limit = RECENTS_LIMIT) {
  const out = [];
  for (const t of Array.isArray(templates) ? templates : []) {
    const ts = t && toMillis(t.last_updated);
    if (ts && typeof t.name === "string" && t.name) out.push({ kind: "template", id: t.name, name: t.name, ts });
  }
  for (const f of Array.isArray(themes) ? themes : []) {
    const ts = f && typeof f.mtime === "number" && Number.isFinite(f.mtime) && f.mtime > 0 ? f.mtime * 1000 : 0;
    if (ts && typeof f.name === "string" && f.name) out.push({ kind: "theme", id: f.name, name: f.name, ts });
  }
  const anims = Array.isArray(animations) ? animations : animations && typeof animations === "object" ? Object.values(animations) : [];
  for (const d of anims) {
    const ts = d && toMillis(d.updated_at);
    if (ts && typeof d.id === "string" && d.id) out.push({ kind: "animation", id: d.id, name: (typeof d.name === "string" && d.name) || d.id, ts });
  }
  out.sort((a, b) => b.ts - a.ts || (a.kind < b.kind ? -1 : a.kind > b.kind ? 1 : 0) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0));
  return out.slice(0, Math.max(0, limit));
}

/** "3 days ago", "yesterday" in the page language (Intl, so no strings of ours). */
export function relativeTime(ts, now, lang) {
  const diff = (ts - now) / 1000;
  const units = [["year", 31536000], ["month", 2592000], ["week", 604800], ["day", 86400], ["hour", 3600], ["minute", 60]];
  try {
    const fmt = new Intl.RelativeTimeFormat(lang || undefined, { numeric: "auto" });
    for (const [unit, secs] of units) {
      if (Math.abs(diff) >= secs) return fmt.format(Math.round(diff / secs), unit);
    }
    return fmt.format(0, "second");
  } catch (_err) {
    return "";
  }
}

/** The styles of the Home view and the Library chip row (logical properties; the colours come from the --bp-* tokens). */
export const homeStyles = css`
  .home {
    display: flex;
    flex-direction: column;
    gap: var(--bp-s5);
    max-width: 1080px;
  }
  .home-section {
    display: grid;
    gap: var(--bp-s3);
  }
  .home-section > h2 {
    margin: 0;
    color: var(--bp-mute);
    font-size: 0.8125rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    text-transform: uppercase;
  }
  .home-create {
    display: flex;
    flex-wrap: wrap;
    gap: var(--bp-s2);
  }
  .home-new {
    display: inline-flex;
    align-items: center;
    gap: var(--bp-s2);
    min-height: 44px;
    padding: 0 var(--bp-s4) 0 var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-ctl);
    background: var(--bp-sheet);
    color: var(--bp-ink);
    font: inherit;
    font-size: 0.875rem;
    font-weight: 500;
    white-space: nowrap;
    cursor: pointer;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .home-new ha-icon {
    --mdc-icon-size: 20px;
    color: var(--bp-acc-text);
  }
  .home-new:hover {
    border-color: var(--bp-acc);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
  }
  .home-new:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .home-recent:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .home-card:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .mc-chip:focus-visible {
    outline: 2px solid var(--bp-focus);
    outline-offset: 2px;
  }
  .home-recents {
    display: grid;
    gap: var(--bp-s1);
    margin: 0;
    padding: 0;
    list-style: none;
  }
  .home-recent {
    display: grid;
    grid-template-columns: auto minmax(0, 1fr) auto;
    align-items: center;
    gap: var(--bp-s3);
    width: 100%;
    min-height: 48px;
    padding: var(--bp-s2) var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-ctl);
    background: var(--bp-sheet);
    color: var(--bp-ink);
    font: inherit;
    text-align: start;
    cursor: pointer;
    box-sizing: border-box;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .home-recent:hover {
    border-color: var(--bp-acc);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
  }
  .home-recent ha-icon {
    --mdc-icon-size: 20px;
    color: var(--bp-mute);
  }
  /* The name and the kind are two lines of one block, so neither can run into the other (also in RTL), and the name
     wraps instead of clipping when the text spacing is widened: the row grows (min-height only, never a fixed height). */
  .home-recent-text {
    display: grid;
    gap: 2px;
    min-width: 0;
  }
  .home-recent-name {
    min-width: 0;
    font-weight: 500;
    overflow-wrap: anywhere;
  }
  .home-recent-kind {
    color: var(--bp-mute);
    font-size: 0.8125rem;
    font-weight: 400;
  }
  .home-recent-when {
    color: var(--bp-mute);
    font-size: 0.8125rem;
    white-space: nowrap;
  }
  .home-cards {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: var(--bp-s3);
  }
  .home-card {
    display: grid;
    align-content: start;
    gap: var(--bp-s1);
    min-width: 0;
    padding: var(--bp-s4);
    border: 1px solid var(--bp-hair2);
    border-radius: var(--bp-r-card);
    background: var(--bp-sheet);
    color: var(--bp-ink);
    font: inherit;
    text-align: start;
    cursor: pointer;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .home-card:hover {
    border-color: var(--bp-acc);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
  }
  .home-card ha-icon {
    --mdc-icon-size: 24px;
    color: var(--bp-acc-text);
    margin-block-end: var(--bp-s1);
  }
  .home-card-title {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    font-size: 1rem;
    font-weight: 500;
  }
  .home-card-count {
    color: var(--bp-mute);
    font-size: 0.875rem;
    font-weight: 400;
    font-variant-numeric: tabular-nums;
  }
  .home-card-desc {
    color: var(--bp-mute);
    font-size: 0.8125rem;
    line-height: 1.4;
  }
  .home-empty {
    display: grid;
    gap: var(--bp-s2);
    padding: var(--bp-s4);
    border: 1px dashed var(--bp-hair2);
    border-radius: var(--bp-r-card);
    color: var(--bp-mute);
  }
  .home-empty strong {
    color: var(--bp-ink);
    font-weight: 500;
  }
  .home-empty p {
    margin: 0;
  }
  .home-skel {
    min-height: 44px;
    border-radius: var(--bp-r-ctl);
    background: var(--bp-surf2);
  }
  .home-skel-row {
    display: flex;
    flex-wrap: wrap;
    gap: var(--bp-s2);
  }
  .home-skel-row > .home-skel {
    width: 132px;
  }
  .mc-chips {
    display: flex;
    flex-wrap: wrap;
    gap: var(--bp-s2);
    padding: var(--bp-s3) var(--bp-s4) 0;
  }
  .mc-chip {
    display: inline-flex;
    align-items: center;
    min-height: 36px;
    padding: 0 var(--bp-s3);
    border: 1px solid var(--bp-hair2);
    border-radius: 999px;
    background: var(--bp-sheet);
    color: var(--bp-ink);
    font: inherit;
    font-size: 0.875rem;
    font-weight: 500;
    white-space: nowrap;
    cursor: pointer;
    transition: border-color var(--ha-animation-duration-fast, 150ms) ease, background-color var(--ha-animation-duration-fast, 150ms) ease;
  }
  .mc-chip:hover {
    border-color: var(--bp-acc);
  }
  /* Selected chip: a 2px border, a heavier label and a check mark in front, so colour is not the only cue. */
  .mc-chip[aria-checked="true"] {
    border-color: var(--bp-sel);
    box-shadow: inset 0 0 0 1px var(--bp-sel);
    background: var(--bp-surf2);
    background: var(--bp-acc-soft, var(--bp-surf2));
    color: var(--bp-ink);
    font-weight: 700;
  }
  .mc-chip[aria-checked="true"]::before {
    content: "";
    flex: none;
    width: 0.3em;
    height: 0.6em;
    margin-inline-end: 0.55em;
    border: solid currentColor;
    border-width: 0 2px 2px 0;
    transform: translateY(-0.08em) rotate(45deg);
  }
  .home-error {
    margin: 0;
  }
  @media (forced-colors: active) {
    .home-new,
    .home-recent,
    .home-card,
    .mc-chip {
      border-color: CanvasText;
    }
    .mc-chip[aria-checked="true"] {
      outline: 2px solid Highlight;
      outline-offset: 1px;
      box-shadow: none;
    }
    .home-new:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .home-recent:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .home-card:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .mc-chip:focus-visible {
      outline: 3px solid Highlight;
      outline-offset: 2px;
    }
    .home-recent-kind,
    .home-recent-when,
    .home-card-count,
    .home-card-desc {
      color: CanvasText;
    }
  }
  @media (pointer: coarse) {
    .mc-chip {
      min-height: 44px;
    }
  }
  :host([data-narrow="true"]) .home-new {
    flex: 1 1 calc(50% - var(--bp-s2));
    min-width: 0;
    white-space: normal;
    overflow-wrap: anywhere;
    text-align: start;
  }
  :host([data-narrow="true"]) .home-cards {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  }
  @media (prefers-reduced-motion: reduce) {
    .home-new,
    .home-recent,
    .home-card,
    .mc-chip {
      transition: none;
    }
  }
`;
