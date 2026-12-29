# WebSocket API

Magic Card Utils is driven entirely through Home Assistant's WebSocket API. Magic Card and the panel use it, and any other custom card can use it too: store its own templates, link to them by name and use the animation library.

- [Calling a command](#calling-a-command)
- [Who can call what](#who-can-call-what)
- [Settings](#settings)
- [Errors](#errors)
- [Pages](#pages)

## Calling a command

Use the connection your card already has through `hass`:

```js
// one result
const result = await hass.callWS({ type: "magic_card_utils/get_templates" });

// a subscription: the callback runs for every event
const unsubscribe = await hass.connection.subscribeMessage(
  (event) => console.log(event),
  { type: "magic_card_utils/subscribe_templates" }
);
unsubscribe(); // when your element disconnects
```

`hass.callWS(msg)` and `hass.connection.sendMessagePromise(msg)` do the same thing.

## Who can call what

| Command | Who |
| --- | --- |
| `get_templates`, `subscribe_templates`, `save_template`, `delete_template` | Admin users |
| `get_animations`, `subscribe_animations` | Any signed-in user |
| `save_animation`, `delete_animation` | Admin users |
| `themes_list`, `themes_get`, `themes_save`, `themes_delete` | Admin users |
| `icons_list`, `icons_get`, `shapes_list`, `images_list`, `images_get`, `theme_presets_list`, `sliders_list`, `sliders_get`, `designs_list`, `designs_get`, `subscribe_library` | Any signed-in user |
| `icons_save`, `icons_delete`, `shapes_save`, `shapes_delete`, `images_save`, `images_delete`, `theme_presets_save`, `theme_presets_delete`, `sliders_save`, `sliders_delete`, `designs_save`, `designs_delete` | Admin users |
| `get_settings`, `card_suggestions/list` | Any signed-in user |

A non-admin user calling an admin command gets Home Assistant's `unauthorized` error.

### Icon and shape library

The Library tab (its Icons and Shapes chips) and the icon picker use the icon and shape library, which is stored in Home Assistant. Saving, renaming, deleting and importing icons and shapes are admin-only. A saved icon is named `mcu:` followed by its id in Home Assistant's icon picker; see [Using icons in Home Assistant](../panel/library.md#using-icons-in-home-assistant).

All these commands have the prefix `magic_card_utils/`, for example `magic_card_utils/icons_list`.

| Command | Fields | What it does |
| --- | --- | --- |
| `icons_list` | none | Lists the saved icons |
| `icons_get` | `ids`, up to 100 | Gets the icons with those ids |
| `icons_save` | `icon`, optional `base_updated_at` | Saves an icon |
| `icons_delete` | `icon_id` | Deletes an icon |
| `shapes_list` | none | Lists the saved shapes |
| `shapes_save` | `shape`, optional `base_updated_at` | Saves a shape |
| `shapes_delete` | `shape_id` | Deletes a shape |
| `images_list` | none | Lists the saved images, with a thumbnail each. The answer's `caps.create_only` is `true` when `images_save` accepts `create_only` |
| `images_get` | `ids`, up to 8 | Gets the images with those ids; unknown ids are left out, more than 8 ids answer `too_many` |
| `images_save` | `image`, optional `base_updated_at`, optional `create_only` | Saves an image. With `create_only: true` it only creates: a taken id answers `exists` and the stored image stays as it was. Don't combine `create_only` with `base_updated_at`; that answers `invalid_format` |
| `images_delete` | `image_id` | Deletes an image; an unknown id succeeds |
| `theme_presets_list` | none | Lists the theme presets |
| `theme_presets_save` | `theme_preset`, optional `base_updated_at` | Saves a theme preset |
| `theme_presets_delete` | `theme_preset_id` | Deletes a theme preset |
| `sliders_list` | none | Lists the saved sliders without their drawings; `parts` names the parts that have one |
| `sliders_get` | `ids`, up to 100 | Gets the sliders with those ids, with their drawings; unknown ids are left out |
| `sliders_save` | `slider`, optional `base_updated_at` | Saves a slider |
| `sliders_delete` | `slider_id` | Deletes a slider |
| `designs_list` | none | Lists the button and gauge designs |
| `designs_get` | `ids`, up to 100 | Gets the designs with those ids; unknown ids are left out |
| `designs_save` | `design`, optional `base_updated_at` | Saves a design; its `module` is `button` or `gauge` |
| `designs_delete` | `design_id` | Deletes a design |
| `subscribe_library` | none | Sends `saved` and `deleted` events for icons, shapes, images, theme presets, sliders and designs |

Limits:

-   500 icons, each up to 32 KiB.
-   200 shapes, each up to 8 KiB, with 3 to 64 points.
-   200 images, each up to 256 KiB. A save over the limit answers `invalid_format` with `too_large`; a text the library refuses answers `forbidden_text` with the word.
-   100 theme presets, each up to 32 KiB.
-   100 sliders, each up to 80 KiB, with up to 32 KiB of drawings.
-   100 designs of all other modules together, each up to 48 KiB.

A dashboard loads the shape list only when a card on it uses a library shape. A dashboard with no such card sends only the `subscribe_library` subscription.

The names come from the command constants in `custom_components/magic_card_utils/library_contract.py`.

### Card suggestions

`magic_card_utils/card_suggestions/list` takes no parameters and returns `{"templates": [{"domain", "file", "template"}], "errors": [{"path", "error"}]}`, sorted by domain and then file name. It reads `/config/magic-card/card-suggestions/<domain>/*.yaml` fresh on every call. See [Card suggestions](../../README.md#card-suggestions) for the rules.

## Settings

`magic_card_utils/get_settings` takes no fields and returns the Google Fonts switch and, while it is on, the Google fonts that each loaded Home Assistant theme names:

```js
const settings = await hass.callWS({ type: "magic_card_utils/get_settings" });
// switch off: { google_fonts: false, theme_fonts: {} }
// switch on:  { google_fonts: true, theme_fonts: { "My theme": [{ name: "Lato", weights: [100, 300, 400, 700, 900] }] } }
```

-   `google_fonts` is `true` only when the **Load Google Fonts** switch is on (Settings → Devices & services → Magic Card Utils → Configure).
-   `version` is the installed Magic Card Utils version, for example `"2026.11.5-beta.1"`. It is left out when Home Assistant cannot report one.
-   `theme_fonts` maps a theme name to the catalogue families its font variables name, light and dark modes together. A theme without Google fonts is left out, and so is Roboto, which Home Assistant ships.

The script that Magic Card Utils adds to every Home Assistant page calls this command once and shares the answer in the browser, so a card does not need to call it:

-   `window.magicCardUtils.settings` is `{ googleFonts, lookGallery }`, plus `version` when the answer carries one. It is missing until the answer arrives, and a failed call counts as off.
-   The script then fires a `mcu-settings` event on `window` with the same object in `detail`.

```js
const googleFontsOn = () => window.magicCardUtils?.settings?.googleFonts === true;
window.addEventListener("mcu-settings", (e) => console.log(e.detail.googleFonts));
```

A change to the switch reaches the browser after a page reload.

## Errors

A refused command rejects the promise with an error object:

```js
try {
  await hass.callWS({ type: "magic_card_utils/delete_template", name: "kitchen" });
} catch (err) {
  err.code;    // for example "linked_cards"
  err.message; // a sentence for people, for example "Cannot delete 'kitchen': still referenced by 2 card(s)"
}
```

Branch on `code`; the `message` wording can change. Codes used by the integration:

| Code | Command | When |
| --- | --- | --- |
| `not_found` | `save_template` | `old_name` names a template that doesn't exist |
| `name_taken` | `save_template` | Renaming to a name that's already used |
| `linked_cards` | `delete_template` | Cards still link to the template |
| `invalid_format` | `save_animation`, `images_save` | `save_animation`: the animation breaks a rule (with an `errors` list), or the library is full (without one). `images_save`: `create_only` was combined with `base_updated_at` |
| `exists` | `images_save` | `create_only` was set and an image with that id is already saved |
| `not_loaded` | Animation commands | The animation library hasn't finished loading |
| `save_failed` | `save_animation`, `delete_animation` | Writing to storage failed |
| `name_taken`, `not_editable`, `edited_by_hand`, `conflict`, `themes_not_included`, `theme_files_off`, `read_failed` | Theme commands | A theme can't be saved, published, deleted or read. See [Themes](themes.md#errors) for each code. `invalid_format` on the theme commands also carries an `errors` list. |

Home Assistant's own codes, like `invalid_format` for a missing or wrong payload field and `unauthorized`, can appear too.

## Pages

- [Templates](templates.md): `get_templates`, `subscribe_templates`, `save_template` with renaming, `delete_template`, the template object and linking.
- [Animations](animations.md): `get_animations`, `subscribe_animations`, `save_animation`, `delete_animation`, the change events and the validation errors.
- [Themes](themes.md): `themes_list`, `themes_get`, `themes_save` and `themes_delete` for the saved themes and the files in `/config/themes`, their results, read-only reasons and errors.
