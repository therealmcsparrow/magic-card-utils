# Troubleshooting

Find the message you see, or the symptom, below.

- [Messages in the panel](#messages-in-the-panel)
- [The panel isn't in the sidebar](#the-panel-isnt-in-the-sidebar)
- [Changes don't show after an update](#changes-dont-show-after-an-update)
- [The pre-release isn't listed](#the-pre-release-isnt-listed)
- [A new icon is missing from the icon picker](#a-new-icon-is-missing-from-the-icon-picker)
- [An icon is one colour in a Home Assistant card](#an-icon-is-one-colour-in-a-home-assistant-card)
- [Delete is disabled](#delete-is-disabled)
- [A linked card stopped finding its template](#a-linked-card-stopped-finding-its-template)
- [Setting up the integration fails](#setting-up-the-integration-fails)
- [A KeyError in the log after you save a dashboard](#a-keyerror-in-the-log-after-you-save-a-dashboard)
- [Reporting a problem](#reporting-a-problem)

## Messages in the panel

| Message | Cause | Fix |
| --- | --- | --- |
| Magic Card isn't installed. Install it from the Marketplace or HACS and add it as a dashboard resource. | No dashboard resource ends in `/magic-card.js` | Install Magic Card through the Marketplace or HACS, or add its resource under **Settings → Dashboards → ⋮ → Resources** as a JavaScript module. Then reload the panel. |
| Install Magic Card to draw icons and shapes here. | The Library tab can't find Magic Card | Install Magic Card as above, then reload the panel. |
| Drawing icons and shapes here needs Magic Card 2026.10.11-beta.1 or newer. Update Magic Card. | The installed Magic Card is older than 2026.10.11-beta.1. A Magic Card that doesn't report its version also counts as older. | Update Magic Card. For a pre-release, see [The pre-release isn't listed](#the-pre-release-isnt-listed). Reload the browser tab. See [Version check](../compatibility/README.md#which-magic-card-version-you-need). |
| Install Magic Card to make sliders here. | The Library tab can't find Magic Card | Install Magic Card as above, then reload the panel. |
| Making sliders here needs Magic Card 2026.12.06-beta.1 or newer. Update Magic Card. | The installed Magic Card has no saved sliders yet | Update Magic Card, then reload the page. |
| Install Magic Card to draw images here. | The Images chip can't find Magic Card | Install Magic Card as above, then reload the panel. |
| Drawing images here needs Magic Card 2026.11.04 or newer. Update Magic Card. | The installed Magic Card is older than 2026.11.04, or doesn't report its version | Update Magic Card, then reload the browser tab. For a pre-release, see [The pre-release isn't listed](#the-pre-release-isnt-listed). See [Version check](../compatibility/README.md#which-version-the-editors-need). |
| Picture not available | An image module or background layer names an image that isn't in the library | Check the id after `mcu-image:` in your YAML, or choose another image. |
| The library is full. | The Images chip lists 200 images, the most the library holds | Delete an image you don't need, then try again. Export it first if you want to keep a copy. |
| The library is full (200 images). Delete one to add another. | You saved a new image in the image editor while the library holds 200 | Delete an image you don't need, then save again. |
| The editor files could not be loaded from Magic Card. Reload the page and try again. | Magic Card is installed, but its editor files didn't load | Reload the page. If it stays, open the browser console (F12) and check for a failed file, then update Magic Card. |
| Magic Card could not be loaded from *url*. | The resource exists but the file failed to load | Open the URL in your browser to check it exists. For a manual install, check the file is at that path. The browser console (F12) has the exact error. |
| Magic Card *version* is too old for Magic Card Utils (…). Update Magic Card. | The installed Magic Card has an older contract version | Update Magic Card and reload. See [Version check](../compatibility/README.md#version-check). |
| Only administrators can create or change icons and shapes. | You are signed in as a non-admin user | Sign in as an admin user. |
| Only administrators can create or change sliders. | You are signed in as a non-admin user | Sign in as an admin user. |
| The Magic Card editor could not be loaded. | Magic Card loaded, but creating its editor failed | Reload the panel. If it stays, check the browser console and update Magic Card. |
| Lovelace card helpers are unavailable until a dashboard has been opened. | Previewing a template for a card type other than Magic Card, before any dashboard was opened in this browser tab | Open any dashboard, then come back to the panel |
| The animation library could not be loaded. | The integration isn't running or is still starting | Check the integration under **Settings → Devices & Services**, wait for Home Assistant to finish starting and click **Try again** |
| The theme editor (*file*) could not be loaded from Magic Card Utils. Reload the page and try again. | The theme editor file, named in the message, is missing from `custom_components/magic_card_utils/www/` or came from another release than the panel | Reload the page. If it stays, update Magic Card Utils, restart Home Assistant and hard refresh the browser. For a manual install, unpack the whole zip again into `custom_components/magic_card_utils`. Click **Try again**. |
| The editor cannot confirm that the file for *name* is unchanged since it last wrote it: it may have been edited by hand, or written by an earlier version. Nothing was changed. Save the theme under a new name instead. (Deleting in the panel: The editor cannot confirm that the theme file is unchanged since it last wrote it: it may have been edited by hand, or written by an earlier version. Nothing was changed. Open the theme and save it under a new name. Deleting inside the editor: Could not delete *name*. The editor cannot confirm that the file is unchanged since it last wrote it: it may have been edited by hand, or written by an earlier version. Nothing was deleted. Save the theme under a new name instead.) | The theme file in `/config/themes` differs from what the editor last wrote, or it was written by a release before this check | Click **Save under a new name**. The new file is fully managed. See [Files edited by hand](../panel/themes.md#files-edited-by-hand). |
| The forum shot (*file*) could not be loaded from Magic Card Utils. Reload the page and try again. | The forum shot file, named in the message, is missing from `custom_components/magic_card_utils/www/` | Same as the theme editor row above. |
| The forum shot doesn't match this Magic Card Utils panel. Reload the page; if that does not help, update Magic Card Utils. | The forum shot file and the panel come from different Magic Card Utils releases | Update Magic Card Utils, restart Home Assistant and hard refresh the browser. |
| The editor parts of Magic Card could not be loaded. The editor ships with Magic Card as magic-card-theme-editor.js: update Magic Card and Magic Card Utils together if it keeps happening. | The theme editor opened but could not load one of its own parts, usually because Magic Card and Magic Card Utils are from different releases | Update Magic Card and Magic Card Utils together, restart Home Assistant and hard refresh the browser. |
| The animation studio could not be loaded. It ships with Magic Card as magic-card-animation-studio.js: … | Magic Card is older than 2026.10.01, or `magic-card-animation-studio.js` isn't next to `magic-card.js` | Update Magic Card. For a manual install, copy `magic-card-animation-studio.js`, `magic-card-path-canvas.<hash>.js` and `magic-card-path-core.<hash>.js` next to `magic-card.js`. Click **Try again**. |
| The animation is not valid (…) | The studio tried to save an animation that breaks a rule | The text in brackets names the field. See [Limits](../concepts/animation-library.md#limits). |
| The animation library is full (at most 200 animations) | You tried to save a new animation with 200 in the library | Delete animations you don't use |
| This file is larger than 1 MB, so it was not read. | An import file is too large | Remove the items you don't need from the file, then import again. |
| This file needs a newer Magic Card (format *major*.x). | The file was exported from a newer Magic Card | Update Magic Card, then import again. |

## The panel isn't in the sidebar

- Only admin users see it. Sign in as an admin.
- The integration was set up with **Show side panel** off. See [Show or hide the side panel](../getting-started/README.md#show-or-hide-the-side-panel).
- The integration didn't start. Check **Settings → Devices & Services** and the Home Assistant log for `magic_card_utils`.

## Changes don't show after an update

1. Make sure the new version is installed: the version in the Marketplace or HACS should match the release.
2. Restart Home Assistant. The panel's script URL gets a new timestamp only when Home Assistant starts, so without a restart your browser keeps the old panel.
3. Reload the browser tab, with Ctrl+F5 on a desktop.

## The pre-release isn't listed

In the Marketplace, pre-releases are hidden until you open Magic Card and choose **Include pre-releases** from the menu (⋮). Then choose **Install another version** to pick the newest beta version. The list holds the newest 30 releases.

In HACS, pre-releases are hidden until you turn on **Show beta versions** in the settings. Turn it on, then open Magic Card and choose **Redownload** from the menu (⋮) to pick the newest beta version.

## A new icon is missing from the icon picker

Home Assistant loads the icon list once for each page load. Reload the page after you save an icon. Check that the icon is on the Icons chip of the Library tab first, and that Magic Card is 2026.10.11-beta.1 or newer.

## An icon is one colour in a Home Assistant card

This is expected. Home Assistant's own cards draw only the outline of an icon, in one colour. Magic Card cards draw the saved icon in full colour. See [Using icons in Home Assistant](../panel/library.md#using-icons-in-home-assistant).

## Delete is disabled

The template is still linked from at least one card; hover the button to see how many. Find the cards with `template: <name>` in their configuration and unlink them, then delete the template. [How linked cards are counted](../concepts/templates.md#how-linked-cards-are-counted) explains what counts.

## A linked card stopped finding its template

The template was renamed or deleted. Renaming doesn't change the cards that link to it. Set `template:` in the card to the new name, or link it again with the template bar in the Magic Card editor.

## Setting up the integration fails

- **"Magic Card Utils is already configured."** The integration can be set up once; it's already there under **Settings → Devices & Services**.
- **An error in the log during setup:** check you run Home Assistant 2024.7 or newer, and that the integration is up to date.

## A KeyError in the log after you save a dashboard

Magic Card Utils 2026.12.03 and older kept listening for dashboard saves after the integration was unloaded or reloaded. Saving its options reloads it. From then on, every dashboard save wrote `KeyError: 'magic_card_utils'` to the log, and every reload added one more listener.

Update to Magic Card Utils 2026.12.04 or newer and restart Home Assistant. The restart removes the listeners that were left behind.

## Reporting a problem

[Open an issue on GitHub](https://github.com/therealmcsparrow/magic-card-utils/issues) with:

- The Magic Card Utils and Magic Card versions.
- Your Home Assistant version.
- What you did, what you expected and what happened.
- Any errors from the browser console (F12) and from the Home Assistant log.

For a security problem, don't open an issue. Follow [SECURITY.md](../../SECURITY.md).
