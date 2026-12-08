# Animations tab

The Animations tab hosts the Magic Card animation studio. There you build keyframe, particle, path and sequence animations and keep them in the shared [animation library](../concepts/animation-library.md). Any card can then use an animation as `preset: custom:<id>`.

The studio itself is part of Magic Card. How to use it is documented in the [Magic Card animation studio documentation](https://github.com/therealmcsparrow/magic-card/tree/main/documentation/animation-studio). This page covers what the integration adds around it.

- [Requirements](#requirements)
- [Loading](#loading)
- [Saving and deleting](#saving-and-deleting)
- [Open one animation directly](#open-one-animation-directly)

The tab lists your animations as cards. See [Panel layout](layout.md) for the toolbar, cards and details pane.

- Each card shows the name and, under it, the kind (Keyframes, Particles, Path or Sequence) and the id. The panel draws no live preview, so the card shows an icon for the kind. Open the animation in the studio to see it play.
- Click a card to see its details: Preview, which says to open the animation in the studio, and Details with the name, id and kind.
- **Open in studio** is the one action. It is the button on the card and in the details pane. Double-clicking a card, or pressing Enter on it, does the same. The cards have no More actions menu: export and delete are in the studio's own list.
- **New animation** and **Import** in the toolbar both open the studio at its own list, which holds both actions.
- **Search animations** filters by name, id and kind. With none saved, the tab says "No animations saved yet". With no match, it says "No animations match your search."

The animation studio, with its own library and editor, fills the whole window, like the icon, shape and image editors. **Close** in its top bar returns to the tab.

## Requirements

- Magic Card 2026.10.01 or newer, added as a dashboard resource of type JavaScript module.
- The file `magic-card-animation-studio.js` in the same folder as your `magic-card.js` resource. Magic Card releases attach it, and the Marketplace or HACS installs it with the card. With a manual install of Magic Card, copy it next to `magic-card.js`.
- The drawing tools of the studio load from two more files in that folder: `magic-card-path-canvas.<hash>.js` and `magic-card-path-core.<hash>.js`, where `<hash>` is a short code that changes with each Magic Card release. The studio asks for them by name the first time you open a Draw tool or a motion path. Copy both next to `magic-card.js`, with the studio file, from the same Magic Card release.

## Loading

The tab loads the animation library when you open it. The studio and Magic Card load the first time you open an animation or choose New animation or Import. The order is:

1. The animation library, from the integration.
2. Magic Card, from your dashboard resource. The studio's preview plays on a real Magic Card.
3. The animation studio, from `magic-card-animation-studio.js` next to `magic-card.js`.

Grey placeholder cards show while the list loads, and a spinner shows while the studio loads. When a step fails, the tab shows a message and a **Try again** button:

| Message | Cause |
| --- | --- |
| The animation library could not be loaded. | The integration isn't running or hasn't finished starting |
| Magic Card isn't installed. Install it from the Marketplace or HACS and add it as a dashboard resource. | No dashboard resource ends in `/magic-card.js` |
| Magic Card could not be loaded from *url*. | The resource exists but the file failed to load |
| Magic Card *version* is too old for Magic Card Utils (…). Update Magic Card. | See [Version check](../compatibility/README.md#version-check) |
| The animation studio could not be loaded. It ships with Magic Card as magic-card-animation-studio.js: update Magic Card to a version that includes it. | Magic Card is older than 2026.10.01, or the studio file is missing next to `magic-card.js` |

[Troubleshooting](../troubleshooting/README.md) has the fixes.

## Saving and deleting

The studio saves, duplicates and deletes animations through the integration. Saving and deleting need an admin, which every user of the panel is.

When the integration refuses a save or delete, a red bar at the top of the tab says why, for example "The animation is not valid (name: At most 80 characters)". Dismiss it with ×. The limits are listed under [Animation library](../concepts/animation-library.md#limits).

Changes reach every open card and panel straight away.

## Open one animation directly

Add `?animation=<id>` to the panel URL to open the Animations tab with that animation, for example:

```
/magic-card-utils?animation=doorbell-wiggle
```

While you work, the panel keeps `?animation=` in the URL in step with the open animation, so you can copy the address to come back to it. An id that isn't a valid animation id (see [Limits](../concepts/animation-library.md#limits)) is ignored, and the panel opens where it would without the link. See [Where the panel opens](README.md#where-the-panel-opens).
