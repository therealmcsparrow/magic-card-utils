# Panel

The integration adds a **Magic Card Templates** panel to the sidebar when **Show side panel** is on (see [Set up the integration](../getting-started/README.md#set-up-the-integration)). Only admin users see it.

The panel has six tabs:

| Tab | What you do there |
| --- | --- |
| [Home](home.md) | Start a new item, reopen what you changed lately and jump to a section |
| [Templates](templates.md) | Search, edit, open in the studio, duplicate, export and delete templates |
| [Animations](animations.md) | Build and manage the shared animation library in the Magic Card animation studio |
| [Themes](themes.md) | Create, edit, save and delete Home Assistant themes in the theme editor that comes with Magic Card Utils |
| [Library](library.md) | Icons, shapes, images, animation presets, theme presets and [your designs](designs.md), one chip for each. The [Icons](library.md#the-icons-chip), [Shapes](library.md#the-shapes-chip) and [Images](images.md) chips replace the old Icons, Shapes and Images tabs |
| [Forum shot](forum-shot.md) | Turn one of your Magic Cards into a picture to post in a forum, in light, dark or both |

Click a tab, or move between them with the arrow keys when a tab has focus.

## Where the panel opens

The panel picks its first view in this order:

1. `?animation=<id>` in the URL opens the Animations tab (see [Open one animation directly](animations.md#open-one-animation-directly)).
2. `?theme=<name>` in the URL opens the Themes tab (see [Themes](themes.md#deep-link)).
3. `?tab=<tab>` in the URL opens that tab. For the Library, `chip=` picks the chip, for example `?tab=library&chip=shapes`.
4. The tab you used last, until you reload the page.
5. Home.

Older links still work. `tab=library` opens the Library on its Icons chip. `tab=icons`, `tab=shapes` and `tab=images` open the Library on that chip.

Everything in the panel updates live. When a template or animation changes anywhere (on another device, in another browser tab or from a card), the panel shows the change without a reload.

## Pages

- [Panel layout](layout.md): the header and tabs, the toolbar, cards, the More actions menu, the details pane, the sheet on narrow screens and the look.
- [Home](home.md): the Create row, Recently changed and the Sections cards.
- [Templates](templates.md): the cards, the YAML group, editing a template, the studio, export, duplicate and delete.
- [Animations](animations.md): what the tab needs, loading, saving and deleting animations, and the `?animation=` link.
- [Themes](themes.md): what the tab needs, how the editor loads, the `?theme=` link, which files it reads and writes, and importing a theme file.
- [Library](library.md): the six chips, import and export, and the icon picker.
- [Images](images.md): the Images chip, its requirements, who can change images, creating an image, Export all and the limits.
- [My designs](designs.md): sliders, buttons, gauges and other module looks of your own, the requirements, and the limits.
- [Forum shot](forum-shot.md): the card table, light and dark, the three looks, the privacy warning, locked cards, fonts and what the area sends.
- [Languages](languages.md): English (UK), English (US) and Dutch, and what follows your profile language.
