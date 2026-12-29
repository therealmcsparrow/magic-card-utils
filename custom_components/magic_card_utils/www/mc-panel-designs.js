// My designs in the panel's Library (sliders and module designs): the previews, what the Design studio saves with, and the
// dialog that lets it take a saved image. No strings: every text is passed in by magic_card_utils_panel.js, the only file that calls tr().
// Tested in tests/panel_designs.test.mjs.
import { css } from "./lit-core.min.js";
import { LazyPreviews } from "./mc-panel-blocks.js";

const CMD_IMAGES_LIST = "magic_card_utils/images_list";
const CMD_IMAGES_GET = "magic_card_utils/images_get";
const ID_RE = /^[a-z0-9][a-z0-9_-]{0,63}$/;
/** A light that is on at 60 %, in a warm colour. */
const LIGHT = { state: "on", attributes: { supported_color_modes: ["rgb"], color_mode: "rgb", brightness: 153, rgb_color: [255, 170, 60] } };
const SENSOR = { state: "60", attributes: { unit_of_measurement: "%" } };
/** Daily weather as an attribute of an entity that declares no forecast feature: the card reads it there and asks nothing. */
function sampleWeather() {
  const day = 86400000;
  const days = [["sunny", 22, 13], ["partlycloudy", 20, 12], ["cloudy", 18, 11], ["rainy", 16, 10], ["partlycloudy", 19, 11], ["sunny", 23, 12], ["windy", 21, 14]];
  const forecast = days.map(([condition, temperature, templow], i) => ({
    datetime: new Date(Date.now() + i * day).toISOString(),
    condition,
    temperature,
    templow,
    precipitation: condition === "rainy" ? 4.2 : 0,
    wind_speed: 8 + i,
    wind_bearing: 200 + i * 10,
  }));
  return { state: "partlycloudy", attributes: { temperature: 21, temperature_unit: "°C", wind_speed_unit: "km/h", precipitation_unit: "mm", forecast } };
}
/** A day of made-up readings between the two times that were asked for. */
function sampleHistory(start, end) {
  const from = Date.parse(start) / 1000;
  const to = Date.parse(end) / 1000;
  const values = [42, 45, 44, 50, 58, 61, 57, 52, 48, 55, 66, 72, 70, 63, 59, 54, 49, 47, 51, 57, 64, 62, 58, 60];
  return values.map((v, i) => ({ s: String(v), lu: from + ((to - from) * i) / values.length }));
}
/** The made-up entity in the preview of each type; a clock and a separator have none. */
const PREVIEW = {
  slider: { id: "light.slider_preview", ...LIGHT },
  button: { id: "light.button_preview", ...LIGHT },
  gauge: { id: "sensor.gauge_preview", ...SENSOR },
  bar: { id: "sensor.bar_preview", ...SENSOR },
  graphs: { id: "sensor.graphs_preview", ...SENSOR },
  clock: {},
  weather: { id: "weather.weather_preview", sample: sampleWeather },
  forecast: { id: "weather.forecast_preview", sample: sampleWeather },
  separator: {},
  light: { id: "light.light_preview", state: "on", attributes: { supported_color_modes: ["color_temp", "hs"], color_mode: "hs", brightness: 180, color_temp_kelvin: 3200, min_color_temp_kelvin: 2000, max_color_temp_kelvin: 6500, rgb_color: [255, 170, 60], hs_color: [34, 76], effect_list: ["Rainbow", "Pulse", "Candle"], supported_features: 4 } },
};
/** Sliders have a store of their own; the other types share one, where each item says its `module`. */
const STORE = {
  slider: { all: "sliders", one: "slider" },
  other: { all: "designs", one: "design" },
};
const storeOf = (module) => (module === "slider" ? STORE.slider : STORE.other);
const listOf = (res, store) => (Array.isArray(res && res[store.all]) ? res[store.all] : []);

/** One saved design with everything in it; undefined when it is gone. */
export async function readDesign(hass, module, id) {
  const store = storeOf(module);
  const list = listOf(await hass.callWS({ type: `magic_card_utils/${store.all}_get`, ids: [id] }), store);
  return list.find((s) => s && s.id === id && (module === "slider" || s.module === module));
}

/** Stores a design. A failure keeps its code; a Magic Card Utils without the command becomes `unsupported`. */
export async function saveDesign(hass, module, input, base) {
  const store = storeOf(module);
  const item = module === "slider" ? input : { ...input, module };
  try {
    const res = await hass.callWS({ type: `magic_card_utils/${store.all}_save`, [store.one]: item, ...(base ? { base_updated_at: base } : {}) });
    return res[store.one];
  } catch (err) {
    if (err && err.code === "unknown_command") throw { ...err, code: "unsupported" };
    throw err;
  }
}

const FRAMELESS = "height: auto; --ha-card-background: transparent; --ha-card-border-width: 0; --ha-card-box-shadow: none;";

/** The card of a preview: one module on its made-up entity. Settings with a template are left out. */
function previewConfig(module, values, drawings) {
  const look = {};
  for (const [k, v] of Object.entries(values || {})) if (!/\{\{|\{%/.test(JSON.stringify(v) || "")) look[k] = v;
  const shown = { ...look, ...(drawings && Object.keys(drawings).length ? { drawings } : {}), id: "design-preview", type: module, ...(PREVIEW[module].id ? { entity: PREVIEW[module].id } : {}) };
  const rows = [{ id: "row", columns: [{ id: "column", modules: [shown] }] }];
  return { type: "custom:magic-card", padding: "4px", rows };
}

/** Home Assistant as a preview sees it: the made-up entity only, and nothing it does reaches the real one. */
function previewHass(real, module, name) {
  const { id, sample, ...fixed } = PREVIEW[module];
  const { state, attributes } = sample ? sample() : fixed;
  const { language, locale, config, themes, selectedTheme, formatEntityState } = real || {};
  const none = async () => () => undefined;
  return {
    language,
    locale,
    config,
    themes,
    selectedTheme,
    states: id ? { [id]: { entity_id: id, state, attributes: { friendly_name: name, ...attributes } } } : {},
    // the condition in the user's language
    ...(sample && formatEntityState ? { formatEntityState } : {}),
    entities: {},
    devices: {},
    areas: {},
    services: {},
    localize: () => "",
    callService: async () => undefined,
    // the history of a graph is answered here; nothing is sent to Home Assistant
    callWS: async (m) => (m && m.type === "history/history_during_period" ? { [id]: sampleHistory(m.start_time, m.end_time) } : {}),
    connection: { subscribeMessage: none, subscribeEvents: none, sendMessagePromise: async () => ({}), addEventListener() {}, removeEventListener() {} },
  };
}

/**
 * The previews of one type in My designs, given to its view through `rowExtra`. Each is a real <magic-card>, built only
 * near the screen. The list has every setting but not a slider's drawings; those are read for the sliders on screen, in
 * one call.
 */
export class DesignRows {
  constructor(el, getHass, module) {
    this._el = el;
    this._module = module;
    this._store = storeOf(module);
    this._hass = getHass;
    this._byId = new Map();
    this._nodes = new Map();
    this._reads = new Map();
    this._pic = null;
    this._shown = true;
    this._failed = false;
    this._timer = 0;
    this._previews = new LazyPreviews({ cap: 12, mount: (host, key) => this._mount(host, key), unmount: (host) => host.firstChild && host.firstChild.remove() });
    this._onChanged = (e) => {
      if (!e || !e.detail || e.detail.kind !== this._store.all) return;
      clearTimeout(this._timer);
      this._timer = setTimeout(() => this.load(), 300);
    };
    window.addEventListener("mcu-library-changed", this._onChanged);
  }

  async load() {
    let list;
    try {
      const res = await this._hass().callWS({ type: `magic_card_utils/${this._store.all}_list` });
      list = listOf(res, this._store).filter((s) => s && (this._module === "slider" || s.module === this._module));
    } catch (_err) {
      this._failed = true; // rows stay without a preview until the view is opened again
      return;
    }
    this._failed = false;
    this._byId = new Map(list.filter((s) => typeof s.id === "string").map((s) => [s.id, s]));
    for (const id of this._nodes.keys()) if (!this._byId.has(id)) this._nodes.delete(id);
    const keys = new Set([...this._byId.values()].map((s) => this._key(s)));
    for (const key of this._reads.keys()) if (!keys.has(key)) this._reads.delete(key);
    // a new function, so the view draws its rows again
    this._el.rowExtra = (kind, id) => this._extra(kind, id);
  }

  /** Whether the view is on screen. Called after every render; what failed is read again only when it comes back. */
  show(on) {
    const back = on && !this._shown;
    this._shown = on;
    if (!on) return this._previews.disconnect();
    if (back && this._pic && this._pic.failed) this._pic = null;
    if (back && this._failed) this.load();
    this._sync();
  }

  stop() {
    clearTimeout(this._timer);
    window.removeEventListener("mcu-library-changed", this._onChanged);
    this._previews.disconnect();
  }

  /** The preview for the inspector: one node per version of a design. */
  picture(id, label) {
    const s = this._byId.get(id);
    if (!s) return null;
    const key = this._key(s);
    if (!this._pic || this._pic.key !== key) {
      const node = document.createElement("div");
      node.className = "design-pic";
      node.setAttribute("role", "img");
      const pic = (this._pic = { key, node, failed: false });
      this._fill(node, s, () => this._pic === pic).then((ok) => (pic.failed = !ok));
    }
    this._pic.node.setAttribute("aria-label", label);
    return this._pic.node;
  }

  _key(s) {
    return `${s.id}\u0001${s.updated_at || ""}`;
  }

  _extra(kind, id) {
    const s = kind === this._store.one ? this._byId.get(id) : null;
    if (!s) return undefined;
    const key = this._key(s);
    let hit = this._nodes.get(id);
    if (!hit || hit.key !== key) {
      const node = document.createElement("div");
      node.className = "mc-card-preview";
      node.setAttribute("data-preview", key);
      node.setAttribute("aria-hidden", "true");
      node.setAttribute("inert", "");
      Object.assign(node.style, { display: "grid", alignItems: "center", minWidth: "96px", minHeight: "40px", overflow: "hidden", pointerEvents: "none" });
      hit = { key, extra: { thumb: node } };
      this._nodes.set(id, hit);
    }
    // the view asks while it renders; the nodes are in the page after that
    if (!this._pending) {
      this._pending = Promise.resolve(this._el.updateComplete).then(() => {
        this._pending = null;
        this._sync();
      });
    }
    return hit.extra;
  }

  _sync() {
    if (!this._shown) return;
    const nodes = [...this._nodes.values()].map((n) => n.extra.thumb).filter((n) => n.isConnected);
    this._previews.sync({ querySelectorAll: () => nodes });
  }

  _mount(host, key) {
    const s = this._byId.get(String(key).split("\u0001")[0]);
    if (!s) return;
    this._fill(host, s, () => this._previews.isMounted(host, key)).then((ok) => {
      if (!ok) this._previews.release(host, key);
    });
  }

  /** Resolves to false when there is nothing to show because something failed. */
  async _fill(host, s, wanted) {
    let drawings;
    if (Array.isArray(s.parts) && s.parts.length) {
      drawings = await this._drawings(s);
      if (!drawings) return false; // without its drawings it would show another slider
    }
    if (!wanted() || host.firstChild) return true;
    try {
      const card = document.createElement("magic-card");
      card.setConfig(previewConfig(this._module, s.values, drawings));
      card.hass = previewHass(this._hass(), this._module, this._module === "button" ? s.name : " ");
      card.setAttribute("inert", "");
      // only the module, in the middle of its box: no card frame of its own
      card.setAttribute("style", FRAMELESS);
      host.appendChild(card);
      return true;
    } catch (err) {
      console.warn("[magic_card_utils] design preview failed", err);
      return false;
    }
  }

  _drawings(s) {
    const key = this._key(s);
    let read = this._reads.get(key);
    if (!read) {
      this._batch ||= new Promise((done) => {
        const ids = (this._batchIds = new Set());
        setTimeout(async () => {
          this._batch = null;
          try {
            const res = await this._hass().callWS({ type: `magic_card_utils/${this._store.all}_get`, ids: [...ids] });
            done(new Map(listOf(res, this._store).map((x) => [x.id, x.drawings])));
          } catch (_err) {
            done(null);
          }
        });
      });
      this._batchIds.add(s.id);
      read = this._batch.then((got) => {
        if (!got) this._reads.delete(key); // the next time it comes on screen may work
        return got ? got.get(s.id) : undefined;
      });
      this._reads.set(key, read);
    }
    return read;
  }
}

/**
 * Puts everything on the page now out of reach, for `el` that is about to cover it. Returns the undo. A browser without
 * `inert` gets the page hidden from assistive technology, and focus that lands there goes to `el`; what is added to the
 * page later, like a dialog of `el`, stays usable.
 */
export function coverPage(el) {
  if ("inert" in HTMLElement.prototype) {
    const behind = Array.from(document.body.children).filter((n) => !n.inert);
    for (const n of behind) n.inert = true;
    return () => behind.forEach((n) => (n.inert = false));
  }
  const behind = Array.from(document.body.children).map((n) => [n, n.getAttribute("aria-hidden")]);
  for (const [n] of behind) n.setAttribute("aria-hidden", "true");
  el.tabIndex = -1;
  const guard = (e) => {
    if (behind.some(([n]) => n.contains(e.target))) el.focus({ preventScroll: true });
  };
  document.addEventListener("focusin", guard);
  return () => {
    document.removeEventListener("focusin", guard);
    for (const [n, was] of behind) {
      if (was === null) n.removeAttribute("aria-hidden");
      else n.setAttribute("aria-hidden", was);
    }
  };
}

/** The images to choose from: `{ id, name, src }`; `src` is empty when `safe` refuses the thumbnail. */
export function pickableImages(reply, safe) {
  return (Array.isArray(reply && reply.images) ? reply.images : [])
    .filter((i) => i && typeof i.id === "string" && ID_RE.test(i.id))
    .map((i) => ({ id: i.id, name: typeof i.name === "string" && i.name ? i.name : i.id, src: safe(i.thumb) }));
}

const dialogStyles = css`
  dialog {
    box-sizing: border-box;
    flex-direction: column;
    gap: 16px;
    width: min(640px, calc(100vw - 32px));
    max-height: min(640px, calc(100vh - 32px));
    padding: 20px;
    border: 1px solid var(--divider-color, #e0e0e0);
    border-radius: 12px;
    background: var(--card-background-color, #fff);
    color: var(--primary-text-color, #212121);
    font-family: var(--ha-font-family-body, Roboto, system-ui, sans-serif);
    font-size: 1rem;
    line-height: 1.5;
  }
  dialog[open] {
    display: flex;
  }
  dialog::backdrop {
    background: rgba(0, 0, 0, 0.5);
  }
  h2 {
    margin: 0;
    font-size: 1.25rem;
    font-weight: 500;
  }
  p {
    margin: 0;
  }
  ul {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 128px), 1fr));
    gap: 12px;
    min-height: 0;
    margin: -4px;
    padding: 4px;
    overflow: auto;
    list-style: none;
  }
  button {
    font: inherit;
    color: inherit;
    cursor: pointer;
  }
  li button {
    display: grid;
    gap: 8px;
    width: 100%;
    padding: 8px;
    border: 1px solid var(--divider-color, #e0e0e0);
    border-radius: 8px;
    background: none;
    text-align: start;
  }
  li button:hover {
    border-color: var(--secondary-text-color, #727272);
  }
  .pic {
    display: grid;
    place-items: center;
    height: 88px;
    border-radius: 6px;
    background: var(--secondary-background-color, #f5f5f5);
  }
  img {
    max-width: 88%;
    max-height: 72px;
    object-fit: contain;
  }
  bdi {
    overflow: hidden;
    font-size: 0.875rem;
    text-overflow: ellipsis;
    white-space: nowrap;
  }
  .cancel {
    align-self: flex-end;
    min-height: 40px;
    padding: 0 16px;
    border: 1px solid var(--secondary-text-color, #727272);
    border-radius: 8px;
    background: none;
  }
  button:focus-visible {
    outline: 2px solid var(--primary-text-color, #212121);
    outline-offset: 2px;
  }
  @media (pointer: coarse) {
    .cancel {
      min-height: 44px;
    }
  }
`;

/**
 * A modal dialog above everything on the page, with the saved images. Resolves to the SVG text of the chosen one, or to
 * undefined when none was chosen; rejects when the images cannot be read. Focus goes back to where it was.
 * `text` = { title, loading, empty, cancel }, `safe` checks a thumbnail, `signal` closes the dialog.
 */
export async function pickImage({ hass, text, safe, signal }) {
  let back = document.activeElement;
  while (back && back.shadowRoot && back.shadowRoot.activeElement) back = back.shadowRoot.activeElement;
  const make = (tag, props = {}) => Object.assign(document.createElement(tag), props);
  const host = make("div");
  const root = host.attachShadow({ mode: "open" });
  // as Lit does for the panel itself: a <style> where the browser has no adopted style sheets
  if (dialogStyles.styleSheet) root.adoptedStyleSheets = [dialogStyles.styleSheet];
  else root.append(make("style", { textContent: dialogStyles.cssText }));
  const dialog = make("dialog");
  dialog.setAttribute("aria-labelledby", "title");
  const status = make("p", { textContent: text.loading });
  status.setAttribute("role", "status");
  const cancel = make("button", { type: "button", className: "cancel", textContent: text.cancel, onclick: () => dialog.close() });
  dialog.append(make("h2", { id: "title", textContent: text.title }), status, cancel);
  root.append(dialog);
  document.body.append(host);
  const closed = new Promise((resolve) => dialog.addEventListener("close", () => resolve(undefined), { once: true }));
  const stop = () => dialog.close();
  if (signal) signal.addEventListener("abort", stop, { once: true });
  dialog.showModal();
  const choice = (async () => {
    const list = pickableImages(await hass.callWS({ type: CMD_IMAGES_LIST }), safe);
    if (!list.length) {
      status.textContent = text.empty;
      return closed;
    }
    const chosen = new Promise((resolve) => {
      const ul = make("ul");
      for (const { id, name, src } of list) {
        const button = make("button", { type: "button", onclick: () => resolve(id) });
        const pic = make("span", { className: "pic" });
        if (src) pic.append(make("img", { src, alt: "", loading: "lazy" }));
        button.append(pic, make("bdi", { textContent: name }));
        const li = make("li");
        li.append(button);
        ul.append(li);
      }
      status.replaceWith(ul);
      ul.querySelector("button").focus();
    });
    const id = await Promise.race([chosen, closed]);
    if (!id) return undefined;
    const res = await hass.callWS({ type: CMD_IMAGES_GET, ids: [id] });
    const image = Array.isArray(res && res.images) ? res.images.find((i) => i && i.id === id) : null;
    if (!image || typeof image.svg !== "string") throw new Error("The image could not be read");
    return image.svg;
  })();
  try {
    return await Promise.race([choice, closed]);
  } finally {
    choice.catch(() => undefined);
    if (signal) signal.removeEventListener("abort", stop);
    host.remove();
    if (back && back.isConnected && typeof back.focus === "function") back.focus();
  }
}
