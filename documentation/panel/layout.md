# Panel layout

Every tab of the panel is built the same way. This page describes the parts you meet on each one.

-   [What you see](#what-you-see)
-   [The toolbar](#the-toolbar)
-   [Cards](#cards)
-   [More actions](#more-actions)
-   [The details pane](#the-details-pane)
-   [Modified only](#modified-only)
-   [Card size](#card-size)
-   [Empty tabs](#empty-tabs)
-   [Loading and confirmations](#loading-and-confirmations)
-   [Narrow screens](#narrow-screens)
-   [Light, dark and fonts](#light-dark-and-fonts)

## What you see

At 1024 px wide or more:

1.  A header and the tabs on one row: Home, Templates, Animations, Themes, Library and Forum shot. Move between tabs with Left, Right, Home and End.
2.  A toolbar.
3.  Your items as cards. The Forum shot tab lists cards in a table, and the Library tab shows Magic Card's library view under its chips, as cards with Magic Card 2026.12.02 or newer.
4.  A details pane on the right for the selected item.

## The toolbar

Templates, Animations, Themes and Forum shot each start with one toolbar. From left to right it holds:

1.  A search field. Upper and lower case don't matter.
2.  A count, such as "3 templates". It follows the search.
3.  The secondary buttons. Templates has **Import** and **Export all**. Animations and Themes have **Import**. Forum shot has none.
4.  The New button, last: **New template**, **New animation** or **New theme**. Forum shot has none.

On Templates, **Export all** reads **Export *n* selected** once you tick cards.

The Library has the same toolbar under its chips, with Magic Card 2026.12.02 or newer: search, a count, **Import**, **Export all** and the New button. With an older Magic Card, the Library keeps the controls of Magic Card's own library view. See [Library](library.md).

## Cards

Each item is a card with its name, a line of facts under it and, where there is one, a preview.

-   Click a card to select it. The details pane shows it.
-   Double-click a card, or press Enter on it, to open it. Space selects it.
-   The main action is a button on the card. Everything else sits under [More actions](#more-actions).

## More actions

The three-dots button on a card opens the **More actions** menu. It holds the actions that are not the main one, such as Duplicate, Export and Delete. An action that is not allowed shows greyed out. Hover it to read why. For example, Delete on a template that cards still link to says how many cards link to it.

Open the menu with a click, or press Down or Up when the button has focus. Move with the arrow keys and close it with Escape. A menu also closes when its card goes away, for example after a delete.

The buttons at the bottom of the details pane follow one pattern on every tab: the main action is filled, the others have an outline, and Delete is an outline in the warning colour. They wrap onto more lines when the pane is narrow. A greyed-out Delete says why in a line of text next to it, and a screen reader reads that reason with the button.

## Dialogs

Edit, Duplicate and Delete on a template open a dialog. While it is open the rest of the panel is switched off: you cannot reach the tabs or the cards with the mouse or the Tab key. Focus moves into the dialog, Tab stays inside it, and Escape closes it. For Delete, focus starts on Cancel. When the dialog closes, focus returns to the button that opened it. If that button is gone, focus goes to the template's card, and if the card is gone too (after a delete), to the current tab.

A selection is cleared when its item is deleted.

## The details pane

The details pane shows the selected card in collapsible groups. A closed group shows its current value in its header, so you can read the main facts without opening it. At the bottom it repeats the card's actions in the same order: the main action first, then the others. At this width the pane sits beside the cards and never covers them.

Drag the grip on the pane's left edge to resize it, between 280 and 560 px. Its label is **Resize details**.

Before you select anything, the pane says "Nothing selected" and "Pick an item".

What each tab shows in the pane:

-   Templates: Details, Preview (the live Magic Card) and YAML. See [Templates](templates.md).
-   Animations: Preview and Details. See [Animations](animations.md).
-   Themes: the theme's modes, variables and where it is kept. See [Themes](themes.md).
-   Forum shot: Card, Colours and Preview. See [Forum shot](forum-shot.md).

## Modified only

Switch on **Modified only** to show just the fields in the pane that differ from their default. Switch it off to see all of them. When nothing differs, the pane says "No changed fields yet."

## Card size

The Templates, Animations and Themes tabs have a size pill in the same place, at the bottom right of the list, with **Smaller rows** and **Larger rows**. It changes the width of the cards and the height of their previews. The size goes from 75% to 150% in steps of 25% and starts at 100%. It is one size for all three tabs. The pill hides while the animation studio or the theme editor is open.

## Empty tabs

A tab with nothing saved yet says so, for example "No templates saved yet." A search with no result says, for example, "No templates match your search." The New and Import buttons stay in the toolbar.

## Loading and confirmations

While a tab loads, grey placeholder cards show where the items will be. They are replaced when the data arrives.

A short message at the bottom of the screen confirms a save, a delete or an export, for example "Template saved", "Template deleted" or "Theme exported".

## Narrow screens

Below 1024 px wide, the details pane opens as a full-height sheet with a back button and the name of the selection. Escape closes the sheet. The tabs scroll sideways and stay on one row, down to a phone width of 375 px.

The page itself never scrolls. The panel is as tall as the window; the header, the tabs, the toolbar and the details pane stay in place. The cards of each tab scroll in their own area, and the details pane scrolls on its own when it is taller than the room. This holds in the side-by-side layout and in the sheet layout.

## Light, dark and fonts

The panel uses your Home Assistant theme colours, so it follows light and dark mode and your theme. The text uses Home Assistant's font. A monospaced font is used only for ids, card types, paths and YAML.

The fonts the panel needs ship with the integration and load from your Home Assistant, so no outside site is asked. Their licences are in the third-party notices: see [Third-party](../../README.md#third-party).
