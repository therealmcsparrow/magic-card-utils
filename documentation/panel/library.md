# Library

The Library keeps the things you make in Magic Card, so every card and every dashboard can use them: icons, shapes, images, animation presets, theme presets and sliders. It lives in your Home Assistant, not in a card's configuration.

- [The chips](#the-chips)
- [What the library holds](#what-the-library-holds)
- [The Icons chip](#the-icons-chip)
- [The Shapes chip](#the-shapes-chip)
- [Using icons in Home Assistant](#using-icons-in-home-assistant)
- [Theme presets](#theme-presets)
- [Import and export](#import-and-export)
- [Who can change the library](#who-can-change-the-library)

The Library tab needs Magic Card 2026.10.11-beta.1 or newer. The Images chip needs 2026.11.04, sliders in My designs need 2026.12.06-beta.1, and all other types 2026.12.06-beta.3. See [Magic Card compatibility](../compatibility/README.md#which-magic-card-version-you-need).

## The chips

A row of chips under the tabs picks what the Library shows: **Icons**, **Shapes**, **Images**, **Animation presets**, **Theme presets** and **Sliders**. The Library opens on Icons. Click a chip, or move between chips with the arrow keys, Home and End.

The panel used to have separate Icons, Shapes and Images tabs. They are now chips. Old links still work: `tab=icons`, `tab=shapes` and `tab=images` open the Library on that chip, and `tab=library` opens it on Icons. The chip is kept in the URL as `chip=`, for example `?tab=library&chip=shapes`.

Under the chips, the panel shows Magic Card's library view, narrowed to that chip. With Magic Card 2026.12.02 or newer, it looks like the other tabs: one toolbar, then your items as cards.

The toolbar holds a search field, a count, **Import**, **Export all** and the New button last: **New icon**, **New shape**, **New image**, or the New button of a design type, such as **New slider** or **New clock**. The count reads "7 items", or "2 of 7 items" while a search hides some. Tick cards and **Export all** reads **Export *n* selected**. Animation presets and Theme presets have no New button, because you make them in the Animations and Themes tabs.

Each card shows a preview, the name, and an **Edit** button, with Rename, Delete, Export and the rest under the three dots (More actions). Animation and theme preset cards have no Edit button. Magic Card's editor fills the panel's content area, and the Design studio fills the whole window; closing it returns you to the Library, with focus on the button you used.

With an older Magic Card, the panel keeps the old look: the view's own search, buttons and ruled rows, with New, Import and Export all in its own toolbar, and on each item Edit, Rename, Delete and Export. Nothing is lost. Update Magic Card to get the cards.

An empty chip shows a short message with its New button, for example "No shapes here yet."

## What the library holds

| Chip | Made in | Used by |
| --- | --- | --- |
| Icons | The SVG editor (New icon) | Any card's icon, and Home Assistant's icon picker |
| Shapes | The shape editor (New shape) | Cards that draw a shape |
| Images | The image editor (New image). See [Images](images.md). | Image modules and background layers |
| Animation presets | The animation studio (Animations tab) | Any card's animation |
| Theme presets | The theme editor (Themes tab), which comes with Magic Card Utils | Your themes |
| My designs | The Design studio (the New button of each type). See [My designs](designs.md). | Slider, button, gauge, bar, graph, clock, weather, forecast, separator and light modules |

## The Icons chip

The Icons chip shows your saved icons. **New icon** opens an empty icon editor. Each icon has Edit, Rename, Delete and Export.

When you have no icons yet, the chip says "No icons here yet."

## The Shapes chip

The Shapes chip shows your shapes, with New shape, Edit, Rename, Delete and Export.

Each shape has a small outline thumbnail and its point count, such as "10 points", or "Corner shape" for a shape made of corners. The thumbnail is a hint of the outline, not the editor's exact output.

A note at the top of the chip explains how cards use a shape:

-   Cards that picked the shape from the library follow your changes.
-   A card that holds its own copy, such as a shape drawn in the card editor, keeps its points. To use this version there, pick the shape again under **My shapes** in the card editor.

After you save a shape, the note changes to "Saved to the library." with the same advice. It clears when you change tab.

When you close an editor after saving, the lists refresh to show the change.

## Using icons in Home Assistant

After you save an icon, Home Assistant's icon picker lists it after a reload of the page. Icons from the library are prefixed `mcu:` in the picker.

Magic Card draws these icons in full colour. Home Assistant's own cards draw only the outline of the icon, in one colour.

If a new icon doesn't appear, reload the page. See [Troubleshooting](../troubleshooting/README.md#a-new-icon-is-missing-from-the-icon-picker).

## Theme presets

In the Themes tab, **Save as my preset** keeps the theme you are editing in the shared library in Home Assistant. Your presets are listed on the Theme presets chip, where you can rename, delete, export and import them.

## Import and export

### Exporting

Export on an item saves it as a file. Exported files hold your presets and, if you fill it in, the author name you typed. They name the Magic Card version that made them. They contain no date, no computer name and no Home Assistant address. Check the author field before you share a file.

### Importing

Click **Import** in the Library, then **Choose a file**. Magic Card checks the file before anything is saved:

- A file larger than 1 MB is not read.
- Files are read with a safe YAML reader. Merge keys (`<<`) are not allowed.
- Each item is checked on its own.
- Scripts, links and external references in SVG are removed, and each removal is listed.
- A file made for a newer Magic Card is refused, with the format version it needs.

If an imported item matches one you already have, choose **Keep both** to keep both, or **Replace them**. Replacing overwrites the saved items.

Theme files are the one exception to the cleaning step. They can point to another website, so they are covered below.

### Importing a theme file

Theme files are imported in the Themes tab, and the Library's Import window accepts them too. Magic Card reads the file on your computer. It downloads nothing while it reads, and it sends nothing to the author.

Some theme files point to a picture or font on another website, or contain card-mod lines. If a file does, the import window lists each setting and the website before you confirm. If you choose **Import anyway**, every browser that shows a dashboard with this theme asks that website for the file, and the website can see the visitor's IP address. Lines that start with `card-mod-` only work when card-mod is installed, and they can restyle any card.

Only import files from people you trust. To avoid all of this, choose **Cancel**, or delete those lines from the file and import it again.

## Who can change the library

Only admin users can create, edit, rename, delete or import library items. Everyone who can open the panel sees the buttons, but an action from a non-admin account shows the message "Only administrators can create or change icons and shapes."

See the [WebSocket API](../api/README.md#who-can-call-what) for which commands need an admin.
