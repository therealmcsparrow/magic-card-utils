# Changelog

All notable changes to Magic Card Utils are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versions use calendar versioning (`YYYY.MM.NN`).

## [2026.12.5-beta.3] - 2026-12-29

A pre-release. Designing anything but sliders needs Magic Card 2026.12.06-beta.3. Everything else works with the same Magic Card versions as 2026.12.5-beta.2. The theme editor, Design studio and Forum shot files come from Magic Card 2026.12.06-beta.3.

### Added
- **Design studio for more modules.** The slider builder is now the Design studio, and you can design buttons, gauges, bars, graphs, clocks, weather, forecasts, separators and lights in it too. A button shows all its states side by side. On a gauge you drag the colour ranges and the thickness of the arc. See [My designs](documentation/panel/designs.md).
- **Right-click menu and animations in the Design studio.** Parts and layers have a menu with copy and paste, also between designs. Parts can move, and some can show a fill effect or a background scene. You choose when an animation plays.

### Changed
- **My designs in the Library.** The Sliders chip is now My designs, with a type for each of these modules. Your saved sliders keep their names, and old links to the Sliders chip still work.
- **Images in a design come from the Library.** Drawings for a slider, and images you put on a design, are chosen from the Images tab. Uploading a file happens there, no longer in the studio.
- **Larger sliders.** A saved slider can be up to 80 KiB, because it can now also have images of its own over or behind it. Its drawings can still be 32 KiB together.

## [2026.12.5-beta.2] - 2026-12-28

A pre-release. Background animations in a slider need Magic Card 2026.12.06-beta.2. Everything else works with the same Magic Card versions as 2026.12.5-beta.1. The theme editor, slider builder and Forum shot files come from Magic Card 2026.12.06-beta.2.

### Added
- **Background animations in a saved slider.** The slider builder has a Background animations section for the track and the fill, with up to four animations, and the preview plays them. The Library saves, exports and imports them with the slider. Export your sliders before you go back to an older version of Magic Card Utils: it does not know sliders with animations and removes them from the Library.

### Changed
- **Images that would freeze the page are refused.** The image library no longer saves an SVG image with so many dashes, with masks and clip paths so heavy, or with shapes so much larger than the image, that a browser needs seconds to draw it. The error says which of the three it is. Ordinary dashed lines are fine. Images already in the library stay there, are still shown and can be exported. Saving, renaming or duplicating one that is over the limit gives the reason. An image that is only slow to draw is still stored, and Magic Card shows a warning when you save or import it. See [Limits](documentation/panel/images.md#limits).
- **Slider drawings that would freeze the page are refused.** The Library no longer saves a slider with a drawing whose line widths or curved shapes are more than 300 times larger than its `viewBox`, with an `<svg>` inside it, or with the unit `objectBoundingBox` on a mask's content or a clip path. The error gives the reason. A slider already in the Library stays there with its drawings, and a card shows the slider's normal part instead. You can export and delete such a slider, but not rename or duplicate it until you replace the drawing. See [Limits](documentation/panel/designs.md#limits).

## [2026.12.5-beta.1] - 2026-12-26

A pre-release. The Sliders part of the Library needs Magic Card 2026.12.06-beta.1. Everything else works with Magic Card 2026.12.01 or newer, the same as 2026.12.04. The theme editor, slider builder and Forum shot files come from Magic Card 2026.12.06-beta.1.

### Added
- **Sliders in the Library.** The Library has a sixth chip, Sliders. **New slider** opens Magic Card's slider builder, where you pick the look of a slider and can use your own drawings for the track, fill and handle. Saved sliders are listed with a preview, and you can edit, rename, duplicate, delete, import and export them. The Home view has a New slider button too. This needs Magic Card 2026.12.06-beta.1 or newer; an older one shows a message on the chip. See [Sliders](documentation/panel/designs.md).

### Fixed
- **Leaving the panel while something loads.** If you went to another page while an editor or a Library list was still loading, the panel went on building it in the background. It now stops, and builds the list again when you come back.

## [2026.12.04] - 2026-12-25

It works with Magic Card 2026.12.01 or newer, the same as 2026.12.03. The theme editor and Forum shot files come from Magic Card 2026.12.04.

### Added
- **Source of the minified files.** The README has a new section, [Source of the minified files](README.md#source-of-the-minified-files). It says the `magic-card-*.js` files in `www/` are built from the Magic Card repository, and how to rebuild them.

### Changed
- **Install steps search first.** The README and [Getting started](documentation/getting-started/README.md) now tell you to search for Magic Card Utils in the Marketplace or in HACS. Adding it by its link, or as a custom repository, is still described for when the search doesn't find it. The HACS badge in the README says Default, because Magic Card Utils is in the HACS default list.
- **Theme editor and Forum shot files rebuilt from Magic Card 2026.12.04.** They carry its version. They work the same as before.

### Fixed
- **A listener stayed behind after a reload.** Unloading or reloading the integration (saving its options reloads it) no longer leaves a Lovelace listener behind. Before, every dashboard save after an unload logged a `KeyError`, and every reload added one more listener. The listener now belongs to the config entry and is removed with it. See [A KeyError in the log after you save a dashboard](documentation/troubleshooting/README.md#a-keyerror-in-the-log-after-you-save-a-dashboard).

## [2026.12.03] - 2026-12-15

It works with Magic Card 2026.12.01 or newer, the same as 2026.12.02. The theme editor and Forum shot files come from Magic Card 2026.12.03.

### Changed
- **Theme editor and Forum shot files rebuilt from Magic Card 2026.12.03.** They carry its version and its updated build tools. They work the same as before.
- **Workflow updates.** The Hassfest check and the Node setup step in the workflows are on their latest versions.

### Removed
- **Space Grotesk font.** The panel no longer ships `fonts/space-grotesk-latin-wght-normal.woff2`; its text has used the Home Assistant font since the redesign. JetBrains Mono stays for code text. The Space Grotesk copy inside the theme editor and Forum shot files, which come from Magic Card, is unchanged.

## [2026.12.02] - 2026-12-08

The redesigned side panel, with everything in 2026.12.2-beta.1 below. It needs Magic Card 2026.12.01 or newer; the Library shows cards with Magic Card 2026.12.02 or newer.

### Changed
- **Library cards.** With Magic Card 2026.12.02 or newer, the Library chips show your icons, shapes, images and presets as cards, under the same toolbar as the other tabs (search, count, Import, Export all and the New button). Older Magic Card versions keep the old list and the view's own toolbar. See [Library](documentation/panel/library.md).

## [2026.12.2-beta.1] - 2026-12-08

Pre-release with the redesigned side panel. It needs Magic Card 2026.12.01 or newer, the same as 2026.12.01.

### Added
- **Home tab.** The panel can open on a new Home tab with a Create row (New template, New animation, New theme and, for admins, New icon, New shape and New image), Recently changed (up to 8 templates, themes and animations) and a card for each section. See [Home](documentation/panel/home.md).
- **Panel links.** `?tab=` and `?chip=` open a tab and a Library chip. The panel opens on `?animation=`, then `?theme=`, then `?tab=`, then the tab you used last, then Home. See [Where the panel opens](documentation/panel/README.md#where-the-panel-opens).
- **Dialogs keep focus.** The Edit, Duplicate and Delete dialogs on Templates are real dialogs: focus moves in, Tab stays inside, Escape closes them, the rest of the panel is switched off, and focus returns to where you were, or to the template's card or the tab when that button is gone.
- **Download on every Forum shot row.** A row, a double-click or Enter makes the picture without picking the card first.

### Changed
- **Panel redesign.** The panel has six tabs: Home, Templates, Animations, Themes, Library and Forum shot. The Icons, Shapes and Images tabs are now chips of the Library, next to Animation presets and Theme presets. The Library opens on Icons. Old `tab=library`, `tab=icons`, `tab=shapes` and `tab=images` links open the Library on the matching chip. See [Panel](documentation/panel/README.md) and [Library](documentation/panel/library.md).
- **One toolbar, cards and a details pane.** Templates, Animations, Themes and Forum shot share one toolbar: search, a count, secondary buttons, then the New button. Items are cards. Click selects a card and shows its details; double-click or Enter opens it. The main action is a button and the rest are in a More actions menu, with the same actions in the details pane. See [Panel layout](documentation/panel/layout.md).
- **Templates.** The ruled list is now cards with a live preview. The YAML view dialog is gone: the YAML is a group in the details pane, with a Copy button, and **View YAML** in the More actions menu opens it. **Edit** now opens the edit view directly. See [Templates](documentation/panel/templates.md).
- **Themes and Animations.** Theme cards show colour swatches, or "Not loaded in Home Assistant" when Home Assistant has not loaded the theme. Animation cards show the kind and no live preview. See [Themes](documentation/panel/themes.md) and [Animations](documentation/panel/animations.md).
- **Size pill on three tabs.** The pill with Smaller rows and Larger rows is on Templates, Animations and Themes, in the same place, and hides while the studio or the theme editor is open.
- **One footer pattern.** The details pane buttons are filled for the main action, outlined for the rest, and an outlined warning button for Delete. A blocked Delete gives its reason to screen readers.
- **Home shows load errors.** When the animation or theme list fails to load, Home says so and offers Try again.
- **Look.** The panel uses your Home Assistant theme colours and font. A monospaced font is used only for ids, card types, paths and YAML. The header and tabs share one row, grey placeholder cards show while a tab loads, and a short message confirms a save, delete or export.
- An invalid `?animation=` link no longer opens Templates. The panel opens where it would without the link.

## [2026.12.01] - 2026-12-04

For Magic Card 2026.12.01. The theme editor, the forum shot and the i18n runtime are exported again from that card release. This release also contains everything in 2026.11.10-beta.1 and 2026.11.10-beta.2.

### Added
- `images_save` takes an optional `create_only`. With it, a save only creates an image: if the id is taken, the command answers the new `exists` error and the stored image stays unchanged. `create_only` together with `base_updated_at` answers `invalid_format`. `images_list` reports `caps.create_only: true` so a client can tell. The images contract is now 1.4.0. See the [API](documentation/api/README.md).

## [2026.11.10-beta.2] - 2026-11-30

For Magic Card 2026.11.11-beta.2. The theme editor and forum shot are exported again from that card release; nothing else changed.

## [2026.11.10-beta.1] - 2026-11-30

For Magic Card 2026.11.11-beta.1, whose card picker reads your own card-suggestion templates through the new command below.

### Added
- **Card suggestions.** The new read-only command `magic_card_utils/card_suggestions/list` lists your own card-suggestion templates from `/config/magic-card/card-suggestions/<domain>/*.yaml`, so Magic Card can offer them on the card picker's By entity tab. One file is one look. Files over 64 KiB, files that are not a mapping, YAML errors and anything past 500 files come back in an `errors` list. Names are checked, paths that leave the folder through links are skipped, and `!include`, `!secret` and `!env_var` are not supported. Any signed-in user can call it. The format is in the Magic Card documentation under Card picker templates.

### Fixed
- The `dark_logo` brand images are removed because they were identical to `logo`, which Home Assistant already uses in dark mode when there is no dark logo. Hassfest flagged the duplicates, and that blocked the HACS default listing.

## [2026.11.09] - 2026-11-27

Pairs with Magic Card 2026.11.10; install this first.

### Changed
- **Theme editor.** A theme file in `/config/themes` that you edited by hand is no longer replaced or deleted. The editor stores a fingerprint (SHA-256) of the text it last wrote for each theme and compares the file with it first, on top of the existing modified-time check. A file that differs, or one written by an earlier release (no fingerprint yet), is refused with the new `edited_by_hand` error and left untouched. The editor shows a banner with a **Save under a new name** button, and the panel's delete message says the editor cannot confirm the file is unchanged, because it may have been edited by hand or written by an earlier version. The new file is fully managed. Saving to Magic Card Utils only still works. Deleting a theme drops its fingerprint. The theme-files contract is now 2.1.0. See [Files edited by hand](documentation/panel/themes.md#files-edited-by-hand).

### Fixed
- Saving a theme under a new name now works for a theme that already exists. It is saved as a new theme, with no link to the old file.
- The languages page now says the theme tools in the panel ship with Magic Card Utils, not with Magic Card.

## [2026.11.08] - 2026-11-26

It pairs with Magic Card 2026.11.09. Install this release first, then update Magic Card.

### Fixed
- A theme without light and dark modes follows Home Assistant's dark mode setting in the theme editor preview, its labels and hints, also when the setting changes while the editor is open.

### Changed
- The test setup has a root `pytest.ini` (asyncio auto mode, tests folder), so `pytest` runs the same way from the repository root.

## [2026.11.07] - 2026-11-26

It pairs with Magic Card 2026.11.08. Install this release first, then update Magic Card.

### Changed
- **Theme editor.** **Save to themes folder** is now a button in the editor's top bar, in place of the Wall tablet preview. While saving to the themes folder is off, or another file uses the theme's name, it stays visible, greyed out, and says why. The Light and Dark switch changes the whole preview, including the sample cards, and a theme without light and dark modes is shown in light.

### Fixed
- The outline under the pointer no longer moves the theme editor canvas, and the top bar wraps on narrow windows so the variables and more buttons stay on screen.

## [2026.11.06] - 2026-11-26

It pairs with Magic Card 2026.11.07. Install this release first, then update Magic Card. The theme editor and the forum shot now come with Magic Card Utils.

### Changed
- **Theme editor and forum shot come with Magic Card Utils.** Their files are in `custom_components/magic_card_utils/www/`, next to the panel, and the Themes and Forum shot tabs load them from there. They no longer need a particular Magic Card version, and nothing is copied into the Magic Card folder. A manual install gets them by unpacking the whole zip into `custom_components/magic_card_utils`.
- **Load failures.** When one of these files cannot load, the tab says "The theme editor (*file*) could not be loaded from Magic Card Utils" or "The forum shot (*file*) could not be loaded from Magic Card Utils", with no version number. A forum shot from another release than the panel shows "The forum shot doesn't match this Magic Card Utils panel". See [Troubleshooting](documentation/troubleshooting/README.md#messages-in-the-panel).

### Added
- The release SBOM lists the licences of the packages and fonts inside these files, and `www/VENDORED.md` says where the files come from. The MIT text for `@types/trusted-types` and the Space Mono licence are included.

## [2026.11.05] - 2026-11-23

It needs Magic Card 2026.11.05 or newer. Install this release first, then update Magic Card. It also includes the changes listed under 2026.11.5-beta.1.

### Added
- `magic_card_utils/get_settings` now reports the installed Utils `version`, and `window.magicCardUtils.settings.version` holds it, so the Magic Card editor can show which Utils is installed. Existing fields are unchanged.
- Magic Card Utils now keeps the themes the editor saves in its own storage (`.storage/magic_card_utils.themes`). Saving a theme always stores it there; saving it to `/config/themes`, where Home Assistant applies it, is a separate choice.
- An **Allow themes to be saved in the themes folder** switch under Settings > Devices & services > Magic Card Utils > Configure. It is off by default. Turning it on shows a disclaimer, and nothing is stored until you confirm. While it is off, themes are still saved, edited and deleted in Magic Card Utils, but nothing is written to or deleted from `/config/themes`.
- The Themes tab shows where each theme stands in the themes folder, and Delete asks each time whether to remove the theme's file too.

### Changed
- Breaking: the theme editor now changes, replaces and deletes only theme files it wrote itself, which start with `# Written by the Magic Card theme editor.`. Hand-written files and files from other tools are read only; copy one and save it under a new name to edit it. Files the editor saved before this version already carry the header, and saving one imports it under the same name.
- Breaking: contract theme-files 2.0.0. `themes_save` stores the theme and writes `/config/themes` only with `publish: true`; `themes_delete` removes the stored theme, and the file only with `file: true`, and returns `{stored, file}`. `themes_list` and `themes_get` add `stored` and `folder`, and `themes_list` adds `writes_enabled` and `storage`. New error `theme_files_off`, new read-only reason `not_own`.
- Saving a theme is refused with `too_large` when all stored themes together would pass 16 MB, before anything is written to `/config/themes`. Stored themes that are over the 256 KB file limit are dropped when Utils starts, as invalid ones already were.
- Breaking: saving to the themes folder needs the new switch, which is off after updating. Turn it on to keep publishing themes.

## [2026.11.5-beta.1] - 2026-11-15

This is a pre-release. It works with the matching Magic Card release, 2026.11.05-beta.1. To install it, choose **Include pre-releases** in the Marketplace, or turn on **Show beta versions** in HACS.

### Added
- A **Look gallery** switch under Settings → Devices & services → Magic Card Utils → Configure. It is off by default, covers the whole Home Assistant install and applies after a page reload. Turning it on shows two screens that name the websites your browser will contact, and confirming turns on the gallery only. Turning the gallery on does not change **Load Google Fonts**; Utils suggests turning it on. Turning the gallery off stops requests to the gallery host only; Google Fonts requests stop only with **Load Google Fonts** off. While the gallery is on and **Load Google Fonts** is off, the options form and the confirm screen suggest turning fonts on and block nothing. See [Look gallery](documentation/look-gallery.md).

### Changed
- Privacy: with the gallery on, the card editor requests the list of looks and preview images from `therealmcsparrow.github.io` (GitHub), and the gallery does not turn on **Load Google Fonts**. While that switch is on, browsers that show a card with a look that uses a Google font also contact Google. With the gallery off, Magic Card sends no request to the gallery host.

## [2026.11.04] - 2026-11-13

It works with Magic Card 2026.11.04, the same as 2026.11.03.

### Security
- The check that rejects control characters in theme values is written so code scanning reads it correctly (GitHub code scanning alert 1). Which characters it allows is unchanged: tab and newline pass, other control characters are refused.

## [2026.11.03] - 2026-11-12

It works with the matching Magic Card release, 2026.11.04.

### Added
- A **Load Google Fonts** switch under Settings → Devices & services → Magic Card Utils → Configure. It is off by default, covers the whole Home Assistant install and applies after a page reload. With it on, every Magic Card font picker shows the full Google Fonts catalogue in a Google tab, and fonts that your Home Assistant theme names load on every Home Assistant page.

### Changed
- Breaking for existing cards: a Magic Card that names a Google font shows a fallback font until this switch is on. Magic Card Utils is now needed for Google fonts.
- Privacy: with the switch on, the browser of everyone who views a dashboard requests fonts from Google. With it off, Magic Card Utils makes no request to Google. See [Google Fonts](documentation/google-fonts/README.md).
- The integration manifest names its category (Helpers), as the Home Assistant marketplace asks. The integration no longer ships a `strings.json`; Home Assistant reads `translations/en.json`.

### Fixed
- Disabling or removing the integration no longer ends in an unload error while the side panel is on.

## [2026.11.02] - 2026-11-12

This stable release holds everything from the 2026.11.2 pre-releases, which are listed below, plus the changes in this section. Use it with Magic Card 2026.11.03, so you no longer need a Magic Card pre-release. If you stayed on 2026.11.01, these are the main changes:

- **Animated library images.** A library image can carry an animation made in Magic Card's image animator.
- **Bigger images.** Each image can be up to 1 MiB, and the library has no image count limit.
- **New panel look.** A header, a one-row tab bar, ruled lists and a right-hand inspector on every tab, in Home Assistant's light or dark mode.
- **Same studios.** Every studio opened from the panel has the same look and top bar, and the animation studio fills the whole window.

### Changed
- The animation studio fills the whole window, with its library, instead of sitting inside the panel. Close in its top bar returns to the Animations tab.
- Every studio opened from the panel puts its top bar in the same order: Close, the studio's name, the name field, the actions, Save, the panel buttons and Help. The icon editor now has the same look as the image editor.

### Fixed
- The tab bar no longer cuts off the last tab at 900 px wide.

## [2026.11.2-beta.2] - 2026-11-11

This is a pre-release. It works with the matching Magic Card release, 2026.11.03-beta.2. To install it, choose **Include pre-releases** in the Marketplace, or turn on **Show beta versions** in HACS.

### Changed
- The Magic Card Templates panel has a new look. A header and a one-row tab bar sit above a ruled list or grid with search and a density pill. A right-hand inspector shows the selection in collapsible groups that display their current value when closed. Nothing was removed: all eight tabs keep their fields and actions.
- Templates: the inspector has a Preview section with the live Magic Card, or the existing error text when it cannot be drawn. Forum shot, Icons and Shapes show their picture preview there too.
- Modified only shows the inspector fields that differ from their default.
- The Animations and Themes tabs have an Open animation studio or Open theme editor button that opens the studio at its list.
- On screens narrower than 1024 px the inspector becomes a full-height sheet with a back button. The tab bar scrolls and stays on one row.
- The panel follows Home Assistant's light or dark mode and uses bundled fonts, with no request to an outside site. Font licences are in the third-party notices.

## [2026.11.2-beta.1] - 2026-11-09

This is a pre-release. It works with the matching Magic Card release, 2026.11.03-beta.1. To install it, choose **Include pre-releases** in the Marketplace, or turn on **Show beta versions** in HACS.

### Added

- **Animated library images.** A library image can carry an animation made in the card's new image animator. The animation is stored in the image record, so every card that shows the image plays it.

### Changed

- **Bigger images.** Each image can now be up to 1 MiB, up from 256 KiB. The size counts the drawing, its bindings and its animation together.
- **No image count limit.** The library no longer stops at 200 images, and it has no total size limit either.
- **Image list.** The list now tells the card the largest image size this version accepts and which images are animated. A card that does not get this information treats Utils as an older version and keeps to 256 KiB without animation.
- **Safety checks on read.** An image whose stored body no longer passes validation is left out when a card asks for it, and a warning goes to the Home Assistant log. At start-up, an image file that has no entry in the list but passes validation is put back.

### Security

- Uploaded, pasted and transferred SVG stays untrusted. Any animation in it is still refused, except the path-morph animation that the card's image editor writes. That animation is accepted only on a path, only with the attributes the editor uses, and only when the image's animation record names it.

### Upgrading and going back

- Use this version with Magic Card 2026.11.03-beta.1 or newer.
- A card older than that keeps working. It shows images over 256 KiB as missing and animated images without motion.
- If you go back to an older Magic Card Utils after saving images over 256 KiB, those images are hidden while the older version runs, because it only accepts images up to 256 KiB. Their files stay in the images folder, and they return when you update Utils again.
- Animated images up to 256 KiB still show in an older Magic Card Utils, without motion. The animation comes back when you update Utils again, as long as you have not saved the image in the meantime.

## [2026.11.01] - 2026-11-06

This stable release holds everything from the 2026.10.12 pre-releases, which are listed below. Use it with Magic Card 2026.11.01, which meets every requirement of the panel, so you no longer need a Magic Card pre-release. If you stayed on 2026.10.11, these are the main changes:

- **Images tab.** Draw and store images in the library, and use them on cards.
- **Forum shot.** Turn one of your cards into a single picture to post in a forum.
- **Templates tab.** Search, export and import templates, and start a new one with New template.
- **Same look on every tab.** Each tab looks like the Images tab, with the action buttons above the list.
- **Full-screen editors.** The animation and theme editors cover the whole screen, like the icon, shape and image editors.
- **Home Assistant Marketplace.** The install, update and troubleshooting steps cover the Marketplace in Home Assistant 2026.11.

### Changed

- **Magic Card UI kit.** The generated file `www/mc-ui-kit.js` is rebuilt from Magic Card 2026.11.01, and `www/VENDORED.md` lists the new checksum.
- **Install steps.** The steps for installing a Magic Card pre-release are removed, because a stable Magic Card now meets every requirement.

## [2026.10.12-beta.7] - 2026-11-06

This is a pre-release. It works with Magic Card 2026.10.12-beta.18 or newer. To install it, choose **Include pre-releases** in the Marketplace, or turn on **Show beta versions** in HACS.

### Added

- **Template export and import.** The Templates tab can download the ticked templates, or all of them, as one JSON file and read such a file back. A template whose name is already in use comes in as a copy, so an import never overwrites anything.
- **New template.** A New template button above the list opens the edit view with an empty Magic Card.

### Changed

- **Same look on every tab.** The Templates tab now looks like the Images tab: a full-width search field, the action buttons above the list, a count, and rows with a tick box, a second line of details and the action icons. The columns for created date and last updated are gone; the row shows the last update.
- **Full-screen editors.** The animation editor and the theme editor now cover the whole screen, like the icon, shape and image editors. Their lists stay inside the tab, with the same search, buttons and rows as the Images tab. The theme editor returns to the tab during Try on dashboard, so the sidebar stays reachable. These need the matching Magic Card release.
- **Forum shot.** The search field, the Download button and the count now sit above the card table, and the privacy notes above them. The tab uses the same text and control sizes as the other tabs.
- **Magic Card UI kit.** The generated file `www/mc-ui-kit.js` is rebuilt from Magic Card 2026.10.12-beta.18, and `www/VENDORED.md` lists the new checksum.

## [2026.10.12-beta.6] - 2026-11-05

This is a pre-release. It works with Magic Card 2026.10.12-beta.17 or newer. To install it, choose **Include pre-releases** in the Marketplace, or turn on **Show beta versions** in HACS.

### Changed

-   **Magic Card UI kit.** The generated file `www/mc-ui-kit.js` is rebuilt from Magic Card 2026.10.12-beta.17, and `www/VENDORED.md` lists the new checksum.
-   **Home Assistant Marketplace.** The install, update, pre-release and troubleshooting steps now cover the Marketplace in Home Assistant 2026.11 next to HACS, and the bug report form lists it as an install method. See [Getting started](documentation/getting-started/README.md#install-through-the-marketplace).
-   **Panel messages.** The message for a missing Magic Card now mentions the Marketplace too. The messages for a Magic Card that is too old now say "Update Magic Card."
-   **Forum shot.** Tests now cover a Magic Card installed under the Marketplace path `/local/community/magic-card/`.

## [2026.10.12-beta.5] - 2026-11-04

This is a pre-release. Everything works with Magic Card 2026.10.12-beta.16 or newer; in HACS, turn on **Show beta versions** to install it.

### Changed

-   **Forum shot.** Cards are listed in a table with the columns Card, Dashboard, View and Status. Click a header to sort, and click a row to pick a card. A card that cannot be used shows Locked with the reason. Google fonts and font addresses in a card are now allowed: the tab shows which sites your browser will ask for the fonts, and the privacy notice above Download says what those requests show. If a font cannot be loaded, no picture is saved. The "nothing leaves Home Assistant" claim is gone from the docs, because font requests go to the font sites. See [Forum shot](documentation/panel/forum-shot.md).
-   **Search templates.** A search field above the Templates table keeps only the templates whose name, description or card type holds the text you type. See [Templates tab](documentation/panel/templates.md#the-table).
-   **Templates table frame.** The rounded frame around the Templates table now shows in Chrome and Edge too.
-   The generated file `www/mc-ui-kit.js` is rebuilt from Magic Card 2026.10.12-beta.16, and `www/VENDORED.md` lists the new checksum.

## [2026.10.12-beta.4] - 2026-11-02

This is a pre-release. Everything works with Magic Card 2026.10.12-beta.14 or newer; in HACS, turn on **Show beta versions** to install it.

### Added

-   **Forum shot.** The panel can turn one of your Magic Cards into a single picture to post in a forum, in light, dark or both, with an option for the Quiet, Living and Glow looks of animated icons. A privacy warning sits above the Download button. The picture is made in your browser and nothing leaves Home Assistant. See [Forum shot](documentation/panel/forum-shot.md).

### Changed

- The generated files `www/mc-i18n.js` and `www/mc-ui-kit.js` are rebuilt from Magic Card 2026.10.12-beta.14, and `www/VENDORED.md` lists the new checksums.

## [2026.10.12-beta.3] - 2026-10-30

This is a pre-release. In HACS, turn on **Show beta versions** to install it.

### Fixed

- The sidebar title follows the language of your Home Assistant server: in Dutch it reads **Magic Card-sjablonen**. Home Assistant cannot translate a custom panel's sidebar title per user, so the panel takes the server language (Settings > System > General) when it starts. Other languages keep **Magic Card Templates**.

## [2026.10.12-beta.2] - 2026-10-29

This is a pre-release. Everything works with Magic Card 2026.10.12-beta.12 or newer; in HACS, turn on **Show beta versions** to install it.

### Changed

- The panel's texts are now bound by key, such as `mcu-panel.panel.save`, instead of by their English wording. Every text has a key in `i18n/en-GB.json`, a Dutch text in `i18n/nl.json` and a US English text in `i18n/en-US.json`. An empty US English or Dutch cell shows the British English text. What you see in the panel does not change.
- Each panel text carries a note for translators and a length limit in `i18n/en-GB.json`.
- The notes for a manual Magic Card install now list the two files the animation studio's drawing tools load next to `magic-card.js`: `magic-card-path-canvas.<hash>.js` and `magic-card-path-core.<hash>.js`. HACS installs them with the card. The panel code is unchanged: it never copied these files, the studio asks for them from the card's folder.
- The generated `www/mc-i18n.js` follows Magic Card i18n contract 2.0.0, and `www/VENDORED.md` lists the new checksum.

### Added

- A Panel i18n check in the validate workflow regenerates the panel text files from the Magic Card commit named in `.magic-card-ref` and fails when a file is stale, a key is missing or a text sits outside `tr()`.

## [2026.10.12-beta.1] - 2026-10-26

The Images tab needs Magic Card 2026.10.12-beta.8 or newer, which is a pre-release: in HACS, turn on **Show beta versions** and install it. Everything else works as before.

### Added

- An Images tab lists the images you drew in Magic Card, with New image, Edit, Rename, Duplicate, Delete, Export, Export all images and Import. It sits after Shapes, and the Library tab lists images too. Everyone can look at an image; only admin users can change one. The tab needs Magic Card 2026.10.12-beta.8 or newer. When yours is older, the tab says so and asks you to update Magic Card in HACS. Export all images saves every image to a file on your device.
- Cards that show a library image refresh when an image is saved or deleted.
- Saved images are stored by Magic Card Utils: up to 256 KiB each, 200 in all, and included in Home Assistant backups.

## [2026.10.11] - 2026-10-22

The Library, Icons and Shapes tabs, icons in the icon picker, and template cards for non-admin users need Magic Card 2026.10.11-beta.2 or newer. Magic Card 2026.10.11 is still a pre-release: in HACS, turn on **Show beta versions** and install it. Everything else works with the stable Magic Card.

### Added

- A Library tab in the panel: your saved icons, shapes, animations and theme presets, with New icon, New shape, Edit, Rename, Delete, Export and Import. Only admin users can change the library.
- An Icons tab lists your saved icons with New icon, Edit, Rename, Delete and Export on each row.
- A Shapes tab lists your saved shapes with New shape, Edit, Rename, Delete and Export on each row. Each row shows a thumbnail of the outline and the point count, such as "10 points", or "Corner shape" for a shape made of corners.
- A note at the top of the Shapes tab says which cards follow a change to a shape, and which keep their own copy.
- The tab order is Templates, Library, Animations, Themes, Icons, Shapes, and the arrow keys follow it.
- Saved icons appear in Home Assistant's icon picker after a reload. Magic Card draws them in full colour; Home Assistant's own cards show a one-colour silhouette.
- Import and export of icons, shapes, animations and theme presets as files. Imports are limited to 1 MB and checked before anything is saved.
- Save as my preset in the Themes tab keeps a theme in your shared library.
- Two read commands, `magic_card_utils/template_get` and `magic_card_utils/subscribe_template`, that any signed-in user can use. They return one template by name, with its `config`, `card_type` and `last_updated` only. Cards can now show a shared template to non-admin users, and a saved, renamed or deleted template reaches an open card straight away. Saving and deleting still need an admin, and `get_templates` and `subscribe_templates` stay admin-only, because their answers include how many cards link to each template.
- The panel is available in English (UK), English (US) and Dutch, following your Home Assistant profile language. Any other language shows English (UK). The sidebar entry stays in English.
- The setup screen is translated into the same three languages.

### Changed

- An older Magic Card shows a message in place of the icon and shape editors.
- The panel uses the same buttons, fields, notices, icon buttons and chips as the Magic Card editor. The Home Assistant header and page tabs are unchanged.
- Dialogs follow the Magic Card look: larger corners, the same shadow and background dimming, a close button with an icon, and labelled fields with help text under them.
- The shape list loads only when a card on the page uses a library shape. A dashboard with no such card does not load it.
- After you save a shape, a status line on the Shapes and Library tabs says the shape was saved. It clears when you change tab.
- Errors and warnings in the panel show as inline notices with an icon, not coloured bars. Table action buttons share one neutral colour and each has an accessible name.
- The README has a My Home Assistant button that opens the repository in HACS.
- The logo no longer has the Magic Card text.

### Fixed

- The 2026.10.09 entry said the Third-party section lists Montserrat. The README lists Lit and @mdi/js only, and the integration ships no font file.

## [2026.10.09] - 2026-10-17

### Added

- Brand images in `custom_components/magic_card_utils/brand/` (`icon`, `logo` and `dark_logo` PNGs, 1x and `@2x`). Home Assistant and HACS show the integration icon and logo from Home Assistant 2026.3. Older versions show a placeholder. The README header shows the logo.
- `SECURITY.md`: how to report a vulnerability privately.
- CI workflow `validate.yml`: hassfest and HACS validation on push, on pull request and weekly.
- Dependabot configuration for GitHub Actions versions.
- CycloneDX SBOM attached to each GitHub release.

### Changed

- Lit 3.3.3 is served from the integration's `www/` folder instead of being loaded from `unpkg.com`. The panel no longer depends on a third-party CDN.
- `manifest.json` declares `issue_tracker`, which links to the GitHub issues page.
- README: the PayPal donation link points to https://www.paypal.biz/therealmcsparrow.
- LICENSE copyright holder is now "McSparrow", year 2026. The MIT text is unchanged.
- README: the License section states that brand assets and the McSparrow and Magic Card names are not covered by MIT. A Third-party section lists Lit and Montserrat. The requirements note the Home Assistant 2026.3 icon and logo behaviour.

### Removed

- Unused `icon.png` and `logo.png` in `custom_components/magic_card_utils/`. The images in `brand/` replace them.
- Non-standard `load_after` key from `manifest.json`. Home Assistant ignores it, and hassfest rejects it. Load order is already set by `dependencies`.

## [2026.10.08] - 2026-10-17

### Added

- **Themes** tab in the Magic Card Templates panel. It loads the Magic Card theme editor (`magic-card-theme-editor.js`, next to `magic-card.js`) when you open it, and lists the theme files in `/config/themes`. It needs Magic Card 2026.10.06 or newer; the tab says so when the editor is missing.
- Four admin-only WebSocket commands for the theme editor: `magic_card_utils/themes_list`, `themes_get`, `themes_save` and `themes_delete`. A save writes only `/config/themes/<name>.yaml`, then reloads Home Assistant's themes. Names that could point outside that folder are refused. Files the editor cannot safely rewrite are listed read only, with a reason.
- A save is refused with `themes_not_included` until `configuration.yaml` loads themes from `/config/themes`, or a theme from that folder is already loaded (for example from a package).
- Deep link `?theme=<name>` opens that theme in the Themes tab. Leaving the tab removes it from the URL.
- Documentation: [Themes](documentation/api/themes.md) for the commands and [Panel](documentation/panel/themes.md) for the tab.

## [2026.10.07] - 2026-10-16

### Fixed

- Saving a template in the edit view showed no error when it failed, for example with an empty name or a name that's already taken. The error now shows next to the Save button.
- After saving a template, the next Save, Duplicate and Delete in the panel did nothing until the panel was reloaded.

## [2026.10.06] - 2026-10-16

### Added

- Documentation in the `documentation` folder: getting started, the panel, concepts (templates and linking, the animation library, storage), the WebSocket API, Magic Card compatibility and troubleshooting.

### Changed

- README shortened to an overview, with links to the documentation.

### Removed

- Unused code in the panel: the old module editor (palette, row, column and module controls, drag and drop) and its styles.

## [2026.10.05] - 2026-10-16

### Changed

- Needs Magic Card 2026.10.01 or newer for the animation studio (`magic-card-animation-studio.js` is attached to that Magic Card release and installed by HACS).
- The panel uses only the installed Magic Card (your dashboard resource) for the editor, studio, preview and animation studio. The editor is created with the card's `getConfigElement()`, ready for Magic Card loading its editor on demand.
- The panel checks the Magic Card version through `window.MagicCard.apiVersion` and asks you to update Magic Card when it's too old. Magic Card versions without `window.MagicCard` still work.

### Removed

- The bundled copy of Magic Card (`www/magic-card.js`) and the bundled fallback for the animation studio. If Magic Card isn't installed, the panel says so.

## [2026.10.04] - 2026-10-15

### Added

- A Shapes tab next to Library lists your saved shapes with New shape, Edit, Rename, Delete and Export on each row. Shapes still show in Library too. It needs a Magic Card that includes the Shapes view; an older one shows all kinds in that tab.

- Animation library: a shared store for the custom animations made in the Magic Card animation studio. Every card can use them as `preset: custom:<id>`.
- WebSocket commands `get_animations`, `subscribe_animations`, `save_animation` and `delete_animation`. Any signed-in user can read the library; saving and deleting need an admin.
- The library holds at most 200 animations of at most 64 KB each. Animations with an invalid id, name, kind or version are refused with `invalid_format` and a list of field errors.
- **Animations** tab in the side panel, next to the Templates tab. It loads the Magic Card animation studio (`magic-card-animation-studio.js`) from the same folder as your dashboard's Magic Card resource. This integration doesn't ship a copy of the studio yet; if it can't be loaded, the tab says so. Open `?animation=<id>` to go straight to one animation.
- Error codes `not_loaded` (library still loading) and `save_failed` (storage write failed) for the animation commands.

### Changed

- README: animation library, Animations tab and animation API documented.

## [2026.10.03] - 2026-10-15

### Fixed

- Text and action buttons in the templates table are now vertically centred in each row.

## [2026.10.02] - 2026-10-15

### Changed

- The **Edit** action now opens the template's YAML and live preview, from where you can edit it with the Magic Card editor.
- Template names in the table are plain text instead of a link.

### Removed

- The separate edit dialog for name, description and card type. These are now edited together with the card in the template editor.

## [2026.10.01] - 2026-10-15

First stable release.

### Added

- A Shapes tab next to Library lists your saved shapes with New shape, Edit, Rename, Delete and Export on each row. Shapes still show in Library too. It needs a Magic Card that includes the Shapes view; an older one shows all kinds in that tab.

- Edit a template's card configuration directly in the templates panel, using the Magic Card editor.
- **Open in studio** action in the templates table: opens a template straight into the full-screen Magic Card studio.
- **Card Type** column in the templates table.
- Bundled copy of the Magic Card editor (`magic-card.js`). The panel loads Magic Card on demand when it isn't loaded yet, preferring your dashboard's Magic Card resource when one exists.
- HACS now requires Home Assistant 2024.7 or newer.
- `.gitignore`.

### Changed

- Lit updated from `lit-element` 2.4.0 to `lit` 3.3.3.
- Static files are served with Home Assistant's `async_register_static_paths` API.
- Magic Card templates are previewed directly, without needing a dashboard to be opened first.
- README rewritten: templates panel, studio, linked-card tracking, rename and delete behaviour, requirements, corrected links and license.

### Fixed

- Integration setup failed with `'.../www/magic-card.js' is not a directory`.
- Templates table was rendered inside the panel header.
- Studio closed immediately or couldn't be opened, because the editor was rebuilt after every change.
- Editor area stayed empty when the panel was opened before any dashboard.
- Template preview showed the card twice.

## initial build - 2026-05-25

### Added

- A Shapes tab next to Library lists your saved shapes with New shape, Edit, Rename, Delete and Export on each row. Shapes still show in Library too. It needs a Magic Card that includes the Shapes view; an older one shows all kinds in that tab.

- Shared template storage for Magic Card, with a WebSocket API (`get_templates`, `subscribe_templates`, `save_template`, `delete_template`).
- Linked-card counting across all dashboards; templates that are still linked can't be deleted.
- Templates side panel with YAML view and preview, plus rename, duplicate and delete actions.
- Config flow with an option to show or hide the side panel.

[Unreleased]: https://github.com/therealmcsparrow/magic-card-utils/compare/2026.12.5-beta.3...HEAD
[2026.12.5-beta.3]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.5-beta.3
[2026.12.5-beta.2]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.5-beta.2
[2026.12.5-beta.1]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.5-beta.1
[2026.12.04]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.04
[2026.12.03]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.03
[2026.12.02]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.02
[2026.12.2-beta.1]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.2-beta.1
[2026.12.01]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.12.01
[2026.11.10-beta.2]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.10-beta.2
[2026.11.10-beta.1]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.10-beta.1
[2026.11.06]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.06
[2026.11.05]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.05
[2026.11.04]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.04
[2026.11.03]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.11.03
[2026.10.12-beta.1]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.12-beta.1
[2026.10.11-beta.2]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.11-beta.2
[2026.10.09]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.09
[2026.10.08]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.08
[2026.10.07]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.07
[2026.10.06]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.06
[2026.10.05]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.05
[2026.10.04]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.04
[2026.10.03]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.03
[2026.10.02]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.02
[2026.10.01]: https://github.com/therealmcsparrow/magic-card-utils/releases/tag/2026.10.01
