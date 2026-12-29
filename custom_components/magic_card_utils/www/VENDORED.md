# Vendored: Lit 3.3.3

`lit-core.min.js` is the only third-party code the panel loads. It is served
from this folder, so the panel needs no CDN and no network access. The panel
also draws a few icon paths from Material Design Icons; those are built into
`mc-ui-kit.js` (see "Generated: Magic Card UI kit" below) and are not code.

| Field | Value |
| --- | --- |
| Package | `lit` 3.3.3 (npm), license BSD-3-Clause (see `LICENSE-lit.txt`) |
| Exports used | `LitElement`, `html`, `css` |
| File | `lit-core.min.js` |
| SHA-256 | `9c889c36b7cc452f3590d556538cf1d07940aad13b706a3c93fcd72f69d2d5c7` |
| npm tarball | `lit-3.3.3.tgz`, SHA-256 `92f8d5bcd63e2d5efc41afd0a3d58a0a0f554ef826af9c8e368887c71949fd4d`, npm integrity `sha512-fycuvZg/hkpozL00lm1pEJH5nN/lr9ZXd6mJI2HSN4+Bzc+LDNdEApJ6HFbPkdFNHLvOplIIuJvxkS4XUxqirw==` |

The `lit` 3.3.3 tarball lists `lit-core.min.js` in its package.json `files`
field but does not ship it, so this file is a one-off bundle of the published
package with esbuild 0.25.10. The repo has no build step. This runs only to
update the vendored file.

```sh
mkdir lit-build && cd lit-build && npm init -y
npm i --save-exact lit@3.3.3 esbuild@0.25.10
echo 'export { LitElement, html, css } from "lit";' > entry.mjs
npx esbuild entry.mjs --bundle --minify --format=esm --target=es2021 \
  --legal-comments=inline --outfile=lit-core.min.js
sha256sum lit-core.min.js
```

esbuild output can differ between platforms or minor versions. The SHA-256
above is the checksum of the committed file.

# Generated: Magic Card UI kit (CSS only)

`mc-ui-kit.js` is the panel's copy of the Magic Card UI kit (contract
`ui-kit` 1.4.0, revision 7). It is generated, never edited by hand. It holds
the kit's CSS as one Lit `css` template (editor tokens, kit tokens, card editor
primitives, notices, chips, empty state, toast) and the few Material Design
Icons paths the panel draws. It has no templates and no custom elements, so the
panel needs no other Magic Card file to load.

| Field | Value |
| --- | --- |
| File | `mc-ui-kit.js` |
| Magic Card version | `2026.11.09` (`MC_UI_KIT_VERSION`) |
| Magic Card commit | `2073a8b` (tag `v2026.11.09`), exported from a clean `git archive` of that commit |
| SHA-256 | `45fa90d7926b61f0e231ef2d81f16f6daf6411780ce0bdc9c469ac765c60b58a` |
| Icons | `@mdi/js` 7.4.47, Apache-2.0 (https://github.com/Templarian/MaterialDesign-JS), licence text in `LICENSE-mdi.txt` |
| Imports | `lit-core.min.js` (`css`, `html`) |

The panel uses the kit for everything inside its content area: buttons, fields,
notices, icon buttons, chips and the empty state. The page header and the page
tab bar are Home Assistant's own chrome and keep HA's variables. The dialogs
keep a layout of their own (they cannot rely on the `mc-ui-window` element, which
exists only after a Magic Card chunk has loaded) but take size, radius, shadow
and scrim from the kit tokens.

Regenerate from a clean checkout of the Magic Card repo, so work in progress
does not reach this file. From the Magic Card repo:

```sh
git archive HEAD | tar -x -C <empty dir inside the repo>
node <empty dir>/tools/export-ui-kit.mjs <this repo>/custom_components/magic_card_utils/www/mc-ui-kit.js
sha256sum <this repo>/custom_components/magic_card_utils/www/mc-ui-kit.js
```

`node tools/export-ui-kit.mjs --check <file>` exits 1 when the file differs from
a fresh export. The output has no date and no path, so the same sources give the
same SHA-256. After regenerating, update the three rows above.

# Generated: Magic Card i18n runtime and panel messages

`mc-i18n.js` is the Magic Card i18n runtime (contract `i18n` 2.0.0): the locale pick from `hass`, the
message formatter with plurals, and the number formatting. `mc-i18n-panel.js` holds the panel's own messages in
English (UK), English (US) and Dutch. Both are generated from the Magic Card repository and never edited by hand.
The panel imports `t`, `tx` and `locale` from `mc-i18n-panel.js`, already bound to its tables, and writes
`tr('mcu-panel.panel.save')`; the id is a key from `i18n/en-GB.json`. The runtime takes message positions only, so
`mc-i18n-panel.js` carries the key to position map and binds `t` and `tx` to it. An empty en-US or nl cell shows the en-GB text.

| Field | Value |
| --- | --- |
| Files | `mc-i18n.js`, `mc-i18n-panel.js` |
| Magic Card commit | the Magic Card main commit written in `.magic-card-ref` (2026.12.06-beta.2), for both files |
| SHA-256 `mc-i18n.js` | `cdef081bbbe418f71af0c2f6e0d2728655d9a1019c6be95654eb61d318a6e1f5` |
| SHA-256 `mc-i18n-panel.js` | `e8e0e387997e92a411f8d8b4964425a093db37445f73dd197aa56c8c63c02866` |
| Sources in this repo | `magic_card_utils_panel.js` (the `tr()` calls), `i18n/en-GB.json` (English, notes and length limits), `i18n/nl.json` (written by hand, with the hash of the English it was made from), `i18n/en-US.json` (generated) |

The exporter reads the panel source and runs the drift checks: every message is a literal, has an en-US and a nl
entry with the same arguments, parses, uses British spelling, has a note and a length limit, and no user text sits outside `tr()`. Then it writes
both files and `i18n/en-US.json`. From the Magic Card repo, after a commit:

```sh
git archive HEAD | tar -x -C <empty dir inside the repo>
node <empty dir>/tools/i18n-export.mjs <this repo>/custom_components/magic_card_utils/www --mcu <this repo>
sha256sum <this repo>/custom_components/magic_card_utils/www/mc-i18n.js <this repo>/custom_components/magic_card_utils/www/mc-i18n-panel.js
```

Add `--check` to write nothing and exit 1 when a file is stale or a check fails. After regenerating, update the
two SHA-256 rows. A new or changed panel message needs its entry in `i18n/en-GB.json` and its Dutch text in
`i18n/nl.json` first.

The config flow does not use these files. Home Assistant reads `translations/en.json`, `en-GB.json` and
`nl.json` in the integration folder. Custom integrations ship no `strings.json`.

# Vendored: panel font (JetBrains Mono)

The panel draws its code text (YAML, ids) in one self-hosted font, served from `fonts/` so it needs no font host and
no network access. It loads with the FontFace API under the name `MCU JetBrains Mono`; if the file fails to load,
the system monospace font stays. Other panel text uses the Home Assistant font. The panel no longer ships Space
Grotesk (removed after 2026.12.02).

| Font | File | Package (npm) | SHA-256 |
| --- | --- | --- | --- |
| JetBrains Mono | `fonts/jetbrains-mono-latin-wght-normal.woff2` | `@fontsource-variable/jetbrains-mono` 5.3.0 | `18be452724bfdc236c074ca94a249a7f41a86752c7d04ab258ce9ed5651f6a7e` |

The font is licensed under the SIL Open Font License 1.1 (SPDX: OFL-1.1). The full licence text and the
copyright line are in `fonts/OFL.txt`, next to the font file:

- JetBrains Mono: Copyright 2020 The JetBrains Mono Project Authors (https://github.com/JetBrains/JetBrainsMono)

The file is `files/jetbrains-mono-latin-wght-normal.woff2` from the published 5.3.0 package, unchanged. The font declares no Reserved Font Name. The file is the Latin, variable-weight WOFF2 subset from the
Fontsource package, so it is a Modified Version under the SIL Open Font License 1.1 (definitions and
section 3): converted to WOFF2 and reduced to a subset of the characters. It keeps its original family
name, keeps the copyright notice and licence, is distributed under the same licence and is never sold on
its own. The licence covers the font only, not Magic Card Utils.

# Generated: Magic Card theme editor, Design studio and forum shot

`magic-card-theme-editor.js`, `magic-card-design-studio.js`, `magic-card-forum-shot.js` and the hashed chunks next to them
(`magic-card-design-button.*.js`, `magic-card-design-gauge.*.js`, `magic-card-design-slider.*.js`,
`magic-card-google-fonts.*.js`, `magic-card-i18n-icons.*.js`, `magic-card-i18n-labels.*.js`,
`magic-card-icon-library.*.js`, `magic-card-path-core.*.js`, `magic-card-shape-path.*.js`, `magic-card-studio-fonts.*.js`, `magic-card-svg-css.*.js`,
`magic-card-theme-presets.*.js`) are built from the
Magic Card repository by `tools/export-utils-tools.mjs`. They are generated, never edited by hand. Magic Card is
open source and these files are its own code; the third-party parts bundled into them are listed below.

| Field | Value |
| --- | --- |
| Magic Card version | `2026.12.06-beta.2` (`magic-card-tools.json`, `version`) |
| Magic Card commit | `6d7527a5fe232fa7d01106134e6799b2dba69b8d`, recorded in `.magic-card-ref` |
| SHA-256 | one per file in `magic-card-tools.json`, `files` |
| Bundled components | `magic-card-tools.json`, `bundled` (the export writes it, so it is the list to check) |

Regenerate with `node tools/export-utils-tools.mjs <this repo>/custom_components/magic_card_utils/www` from the
Magic Card repo at the commit in `.magic-card-ref`. `--check` exits 1 when the files differ from a fresh export.
After regenerating, update the commit and version rows and check every package and font in `bundled` against the
table below. A package that is not in the table needs a licence text file here before release; the release
workflow reads the mapping in `.github/workflows/release.yml`.

| Bundled component | Version | Licence | Licence text |
| --- | --- | --- | --- |
| `lit` | 3.3.3 | BSD-3-Clause | `LICENSE-lit.txt` |
| `lit-html` | 3.3.3 | BSD-3-Clause | `LICENSE-lit.txt` |
| `lit-element` | 4.2.2 | BSD-3-Clause | `LICENSE-lit.txt` |
| `@lit/reactive-element` | 2.1.2 | BSD-3-Clause | `LICENSE-lit.txt` |
| `@lit-labs/ssr-dom-shim` | 1.6.0 | BSD-3-Clause | `LICENSE-lit.txt` |
| `@mdi/js` | 7.4.47 | Apache-2.0 | `LICENSE-mdi.txt` |
| `@types/trusted-types` | 2.0.7 | MIT | `LICENSE-trusted-types.txt` |
| Space Grotesk (font) | n/a | OFL-1.1 | `fonts/OFL.txt` |
| Space Mono (font) | n/a | OFL-1.1 | `fonts/OFL.txt` |

The two fonts are embedded as WOFF2 data in `magic-card-studio-fonts.*.js` under the names `MC Space Grotesk` and
`MC Space Mono`. Copyright lines (also in `fonts/OFL.txt` and in the chunk itself):

- Space Grotesk: Copyright 2020 The Space Grotesk Project Authors (https://github.com/floriankarsten/space-grotesk)
- Space Mono: Copyright 2016 The Space Mono Project Authors (https://github.com/googlefonts/spacemono)

Neither font declares a Reserved Font Name. The embedded files are Modified Versions under the SIL Open Font
License 1.1 (converted to WOFF2 and subset), keep their family names, notice and licence, and are never sold on
their own. The licence covers the fonts only.

Draft. Have a qualified lawyer review before publishing.
