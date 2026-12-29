# Magic Card Utils

<p align="center">
  <img src="https://raw.githubusercontent.com/therealmcsparrow/magic-card-utils/main/custom_components/magic_card_utils/brand/logo@2x.png" alt="Magic Card logo" width="160">
</p>

[![HACS][hacs-badge]][hacs-url]
[![GitHub Release][version-badge]][version-url]
[![GitHub License][license-badge]][license-url]
[![GitHub Last Commit][last-commit-badge]][last-commit-url]
[![GitHub Issues][issues-badge]][issues-url]

## Introduction

Magic Card Utils is the Home Assistant integration behind [Magic Card](https://github.com/therealmcsparrow/magic-card). It stores templates, icons, shapes, animations, theme presets and your own designs in one place, so every dashboard shares them. Save a card once as a template, link it from any number of dashboards, and manage everything from a sidebar panel.

## Features

- **Shared templates:** save a card as a template and link it from any dashboard. Changes reach every linked card straight away.
- **Linked card tracking:** the integration counts which cards use each template and won't delete a template that's still in use.
- **Templates panel:** browse, preview, edit, duplicate and delete templates, or open one straight into the full-screen Magic Card studio.
- **Animation library:** keep the custom animations from the Magic Card animation studio in one place, for every card and every user.
- **Icon and shape library:** draw icons and shapes without a card, on the Icons and Shapes chips of the Library tab. Saved icons appear in Home Assistant's icon picker after a reload, and Magic Card draws them in full colour. Home Assistant's own cards show them as one-colour silhouettes.
- **Image library:** draw images in Magic Card's image editor, keep them on the Images chip of the Library tab and show them in image modules and background layers. Saved images are included in Home Assistant backups, and every user can see them. See [Images](documentation/panel/images.md) and the [Images section](#images) below.
- **Design studio:** design your own slider, button, gauge, bar, graph, clock, weather, forecast, separator or light and keep it in My designs, in the Library tab. See [My designs](documentation/panel/designs.md).
- **Forum shot:** turn one of your Magic Cards into a picture to post in a forum, in light, dark or both. The forum shot comes with Magic Card Utils, so it does not depend on the Magic Card version. The picture is made in your browser. For a card with web fonts, your browser asks the font sites shown on the tab for them. See [Forum shot](documentation/panel/forum-shot.md).
- **Look gallery:** an optional switch that lets the Magic Card editor browse looks that other people shared. Off by default. Turn it on under Settings → Devices & services → Magic Card Utils → Configure → **Look gallery**, confirm the two screens, then reload the page. Turning the gallery on does not change Load Google Fonts; Utils suggests turning it on. See [Look gallery](documentation/look-gallery.md).
- **Google Fonts:** an optional switch that gives every Magic Card font picker the full Google Fonts catalogue. Off by default. Turn it on under Settings → Devices & services → Magic Card Utils → Configure → **Load Google Fonts**, then reload the page. See [Google Fonts](documentation/google-fonts/README.md).
- **Theme presets:** keep your own theme presets in the shared library, and import or export them as files.
- **Import and export:** move icons, shapes, animations, theme presets and designs between Home Assistant installations. Imports are size-limited and checked before anything is saved. See [Library](documentation/panel/library.md).
- **Theme editor:** create and edit Home Assistant themes in a Themes tab. The editor comes with Magic Card Utils, so update Magic Card Utils and Magic Card together. It has a live preview and a Try on dashboard button. Themes are saved in Magic Card Utils. Once you turn on **Allow themes to be saved in the themes folder**, the editor can also save them to `/config/themes`, where Home Assistant applies them, and it only changes or deletes files it wrote itself. If you edit such a file by hand, the editor leaves it alone and offers **Save under a new name**; the same goes for files written by an earlier release.
- **Languages:** English (UK), English (US) and Dutch, following your Home Assistant profile language.
- **Templates for every user:** non-admin users see shared templates on cards too. Only admins can change them.
- **WebSocket API:** other custom cards can store and link their own templates and use the animation library.

## Requirements

- Home Assistant **2024.7** or newer.
- The integration icon and logo show in Home Assistant from **2026.3**. They also show in the Marketplace list on Home Assistant 2026.11 and newer. Older versions and the older HACS list show a placeholder.
- [Magic Card](https://github.com/therealmcsparrow/magic-card), installed through the Marketplace or HACS (or added as a dashboard resource of type JavaScript module). The panel uses the installed Magic Card; Magic Card Utils doesn't ship its own copy.
- Magic Card **2026.10.01** or newer for the Animations tab.
- Magic Card **2026.10.11-beta.1** or newer for the Library tab and for icons in Home Assistant's icon picker.
- Magic Card **2026.10.11-beta.2** or newer for template cards that non-admin users can see.
- Magic Card **2026.11.04** or newer for the Images chip and for library images on cards.
- Magic Card **2026.12.06-beta.3** or newer for designing all types, or **2026.12.06-beta.1** for sliders only.
- Magic Card **2026.12.02** or newer for the Library as cards under the panel toolbar. Older versions show the Library as a list.

Magic Card 2026.12.06-beta.1 meets all of these. The Themes tab and the Forum shot tab need no particular Magic Card version, because their files are part of Magic Card Utils.

## Check a genuine release

Releases are built by a GitHub Actions workflow, and the Marketplace and HACS install the `magic_card_utils.zip` it attaches. Each release also carries an SBOM, `magic_card_utils.sbom.cdx.json`. You can check a download in the browser or with the GitHub CLI: see [Check a genuine release](documentation/security/check-a-genuine-release.md).

## Installation

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=therealmcsparrow&repository=magic-card-utils&category=integration)

Click the button above to open the repository on your own Home Assistant. On 2026.11 or newer it opens the Marketplace. On older versions it opens HACS, which must be installed. Install it and restart Home Assistant.

### Marketplace (Home Assistant 2026.11 or newer)

1. Go to **Settings → Marketplace**.
2. Search for **Magic Card Utils**.
3. Install **Magic Card Utils**.
4. Restart Home Assistant.

If the search doesn't find it, add it by its link: choose **Add from link** and enter `https://github.com/therealmcsparrow/magic-card-utils`. The first time, Home Assistant asks you to accept its risk notice and to connect GitHub.

### HACS (Home Assistant before 2026.11)

1. Open HACS in Home Assistant.
2. Search for **Magic Card Utils** and click **Download**.
3. Restart Home Assistant.

If the search doesn't find it, add it as a custom repository: open the menu (⋮) in the top right, select **Custom repositories**, and add `https://github.com/therealmcsparrow/magic-card-utils` with type **Integration**. Then download it as above.

### Manual installation

1. Download `magic_card_utils.zip` from the latest release.
2. In your Home Assistant configuration directory, make the folder `custom_components/magic_card_utils`.
3. Unpack the zip into that folder, so that `custom_components/magic_card_utils/manifest.json` exists.
4. Restart Home Assistant.

The theme editor and the forum shot are in the same zip. They end up in `custom_components/magic_card_utils/www/`, next to the panel, and you copy nothing into the Magic Card folder. Keep every file in that folder from the same release. After an update, restart Home Assistant and hard refresh the browser.

## Configuration

1. Go to **Settings → Devices & Services**.
2. Click **+ Add Integration** and search for **Magic Card Utils**.
3. Choose whether to show the side panel, then click **Submit**.

The **Magic Card Templates** panel then appears in the sidebar of admin users. It has six tabs. Every tab (apart from Home and the Library) has one toolbar: search on the left, a count, then Import and Export all, then the New button. Items are cards. Click a card to see its details; double-click it or press Enter to open it. The main action is a button, and the rest are in the More actions menu. See [Panel layout](documentation/panel/layout.md).

- **Home:** buttons to start a new template, animation, theme, icon, shape, image or slider, your last changes, and a card for each section.
- **Templates:** every template with its card type, linked cards and last update, and buttons to edit it (the Magic Card editor) or open it in the studio. Duplicate, Export and Delete are in the More actions menu, and the details pane shows the YAML with a Copy button and a live preview. Above the cards you can search, export, add and import templates.
- **Animations:** your animations as cards, with a button to open each in the Magic Card animation studio and the shared animation library.
- **Themes:** the theme editor, which comes with Magic Card Utils. It lists the themes saved in Magic Card Utils and the theme files in `/config/themes`, and creates, edits, saves and deletes themes. Saving to the themes folder is off until an administrator turns on **Allow themes to be saved in the themes folder** under Configure, which shows a disclaimer first. The editor changes or deletes only files it wrote itself; other files are read only and can be copied under a new name. Saving to the themes folder also needs the include lines in `configuration.yaml`, which the tab shows when they are missing. The [Magic Card theme documentation](https://github.com/therealmcsparrow/magic-card/blob/main/documentation/themes/README.md) covers the editor itself.
- **Library:** six chips: Icons, Shapes, Images, Animation presets, Theme presets and My designs. It opens on Icons. Each chip lets you create, edit, rename, delete, export and import its items, with the controls of Magic Card's library view.
- **Forum shot:** your Magic Cards in a table, with a Download button on every row. See [Forum shot](documentation/panel/forum-shot.md).

Library images (the Images chip) can be seen by every user; only admins change them.

Only admin users can create, change, rename, delete or import library items.

After an update, restart Home Assistant so your browser loads the new panel.

## Images

Library images are drawings you make in Magic Card's image editor and save to the library. Dashboards show them in an image module or as a background layer.

- Magic Card Utils stores them in Home Assistant's own storage, in `config/.storage/`. They are included in Home Assistant backups.
- Each image can be up to 1 MiB. That counts the drawing, its bindings and its animation together. The library has no limit on the number of images or on its total size, so keep an eye on how much space the images take in your backups.
- An image can carry an animation made in Magic Card's image animator. It is saved in the image itself, so every card that shows the image plays it.
- Uploaded or pasted SVG stays untrusted. Any animation inside it is removed on import, apart from the path morphs that the image editor writes itself.
- Every user who can log in to Home Assistant can see and use the images. Only administrators can create, change, rename, delete or import them.
- The Images chip of the Library tab lists the images. Each image has Duplicate, Rename and Delete, and Export all images saves every image to a file on your device.
- The Images chip needs Magic Card **2026.11.04** or newer. Images over 256 KiB and animated images need the Magic Card release that matches this version. An older card still works, but it shows the large images as missing and the animated ones without motion.

A drawing can show the layout of your home, so check what goes into it. For what is stored, who can read it and what an export file holds, see the [Magic Card privacy page for images](https://github.com/therealmcsparrow/magic-card/blob/main/documentation/images/privacy.md). The [Images page](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/images.md) covers the chip in detail.

## Card suggestions

You can add your own looks to Home Assistant's card picker. Put one YAML file per look in `/config/magic-card/card-suggestions/<domain>/`, where `<domain>` is the entity domain, such as `light` or `sensor`. Magic Card offers each file on the picker's **By entity** tab for entities of that domain.

- One file is one look. Only `.yaml` and `.yml` files directly inside a domain folder are read.
- Domain folder names use lowercase letters, digits and underscores. File names use letters, digits, spaces, dots, dashes and underscores.
- A file can be up to 64 KiB, and at most 500 files are read. A file that is too big, is not a mapping or has a YAML error is skipped and reported to Magic Card.
- `!include`, `!secret` and `!env_var` do not work in these files.
- Edits show up the next time the picker opens, with no restart. Any signed-in user can read the list, and only the files in that folder are read.

The file format is described in the Magic Card documentation, in [Card picker templates](https://github.com/therealmcsparrow/magic-card/blob/main/documentation/editor/README.md#card-picker-templates).

## Documentation

The [documentation](https://github.com/therealmcsparrow/magic-card-utils/tree/main/documentation) covers everything in detail:

| Topic | Covers |
| --- | --- |
| [Getting started](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/getting-started/README.md) | Requirements, installing, setting up, updating and removing |
| [Panel](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/README.md) | All six tabs, the toolbar, cards and details pane |
| [Forum shot](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/forum-shot.md) | The card table, Download on every row, locked cards, fonts, the three looks, the privacy warning and what the area sends |
| [Library](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/library.md) | The six chips (Icons, Shapes, Images, Animation presets, Theme presets and My designs), import and export, and the icon picker |
| [Languages](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/languages.md) | English (UK), English (US) and Dutch, and what follows your profile language |
| [Google Fonts](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/google-fonts/README.md) | The Load Google Fonts switch, the font pickers, theme fonts, image text and privacy |
| [Look gallery](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/look-gallery.md) | The Look gallery switch, its two confirmation screens, turning it off and privacy |
| [Concepts](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/concepts/README.md) | Templates and linking, linked-card counting, the animation library and where the data is stored |
| [WebSocket API](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/api/README.md) | Every command, payload, event and error code, for other custom cards |
| [Magic Card compatibility](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/compatibility/README.md) | Which Magic Card version each tab needs, and the version check |
| [Troubleshooting](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/troubleshooting/README.md) | Every panel message, its cause and the fix |

The [changelog](https://github.com/therealmcsparrow/magic-card-utils/blob/main/CHANGELOG.md) lists what changed in each release.

## Privacy

Magic Card Utils has no telemetry and sends nothing to the author. Its only requests to other websites are the optional Google Fonts one and the optional look gallery one described below, and both are off by default. With the look gallery on, the card editor asks `therealmcsparrow.github.io` (GitHub) for the list of looks and their previews, and GitHub sees your IP address. Many looks use Google fonts; while Load Google Fonts is on, browsers that show such a look also contact Google, which sees the address too. Turning the gallery on does not change Load Google Fonts; Utils suggests turning it on. Turning the gallery off stops requests to the gallery host only; Google Fonts requests stop only with Load Google Fonts off. See [Look gallery](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/look-gallery.md#privacy). What you save stays in your own Home Assistant, in `config/.storage/` and, for themes, in `config/themes`. A file you import can point to another website; the import window tells you before you confirm. See [Importing a theme file](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/panel/library.md#importing-a-theme-file).

Google Fonts are off by default. You turn them on with the **Load Google Fonts** switch under Settings → Devices & services → Magic Card Utils → Configure. It covers the whole Home Assistant install, and a change applies when the page is reloaded. When it is on, the browser of everyone who views a dashboard requests font files from Google (`fonts.googleapis.com` and `fonts.gstatic.com`). Google receives the viewer's IP address, browser details and the page address, and logs the request; see [Google's privacy policy](https://policies.google.com/privacy). This includes fonts named by your active Home Assistant theme, which Magic Card Utils then loads on every Home Assistant page. When the switch is off, Magic Card Utils makes no request to Google. The switch does not cover an `@import url(https://fonts.googleapis.com/...)` that a card author typed into a card's custom css. That is an address the author chose, and the browser requests it either way.

## Support

If you have any issues with this integration, please [open an issue on GitHub](https://github.com/therealmcsparrow/magic-card-utils/issues). The [troubleshooting page](https://github.com/therealmcsparrow/magic-card-utils/blob/main/documentation/troubleshooting/README.md#reporting-a-problem) lists what to include.

Security problems: see [SECURITY.md](https://github.com/therealmcsparrow/magic-card-utils/blob/main/SECURITY.md).

If you'd like to support the project, you can buy me a coffee on [Ko-fi](https://ko-fi.com/mcsparrow) or send a donation via [PayPal](https://www.paypal.biz/therealmcsparrow).

## Contributing

Contributions are welcome! Please open an issue or a pull request on [GitHub](https://github.com/therealmcsparrow/magic-card-utils).

## Source of the minified files

The `magic-card-*.js` files in `custom_components/magic_card_utils/www/` are the theme editor, the forum shot and the chunks they load. They are minified builds of code from the [Magic Card repository](https://github.com/therealmcsparrow/magic-card), not from this one. `magic-card-tools.json` in the same folder names the Magic Card version they come from and lists the SHA-256 of each file.

To rebuild them, check out that version's tag in Magic Card (for example `v2026.11.10`) and run `node tools/export-utils-tools.mjs <path to www>` on Linux. The tool builds from the committed tree and writes the same bytes each time. Add `--check` to compare with an existing folder without writing anything.

## License

This project is licensed under the MIT License. See the [LICENSE](https://github.com/therealmcsparrow/magic-card-utils/blob/main/LICENSE) file for details.

The MIT License covers the source code. It does not cover the brand assets (the files in `images/` and `custom_components/magic_card_utils/brand/`) or the McSparrow and Magic Card names and logos. These are not released under the MIT License.

### Third-party

- **Lit 3.3.3** (BSD-3-Clause): the panel uses a local copy in `custom_components/magic_card_utils/www/` instead of loading it from unpkg.com. The licence text is in `custom_components/magic_card_utils/www/LICENSE-lit.txt`.
- **Panel fonts** (SIL Open Font Licence 1.1): the panel loads its fonts from `custom_components/magic_card_utils/www/` and asks no outside site. The licence text is in `custom_components/magic_card_utils/www/fonts/OFL.txt`.
- **Material Design Icons, @mdi/js 7.4.47** (Apache-2.0): a few icon paths are built into `custom_components/magic_card_utils/www/mc-ui-kit.js`. The licence text is in `custom_components/magic_card_utils/www/LICENSE-mdi.txt`.


[hacs-badge]: https://img.shields.io/badge/HACS-Default-41BDF5.svg
[hacs-url]: https://hacs.xyz/
[version-badge]: https://img.shields.io/github/v/release/therealmcsparrow/magic-card-utils?include_prereleases
[version-url]: https://github.com/therealmcsparrow/magic-card-utils/releases
[license-badge]: https://img.shields.io/github/license/therealmcsparrow/magic-card-utils
[license-url]: https://github.com/therealmcsparrow/magic-card-utils/blob/main/LICENSE
[last-commit-badge]: https://img.shields.io/github/last-commit/therealmcsparrow/magic-card-utils
[last-commit-url]: https://github.com/therealmcsparrow/magic-card-utils/commits/main
[issues-badge]: https://img.shields.io/github/issues/therealmcsparrow/magic-card-utils
[issues-url]: https://github.com/therealmcsparrow/magic-card-utils/issues
