# Templates tab

The Templates tab lists every template saved in Home Assistant. A template is a card configuration that cards on any dashboard can link to by name; see [Templates and linking](../concepts/templates.md).

- [The cards](#the-cards)
- [Export and import](#export-and-import)
- [Actions](#actions)
- [The YAML group](#the-yaml-group)
- [Edit a template](#edit-a-template)
- [Open in studio](#open-in-studio)
- [Duplicate](#duplicate)
- [Delete](#delete)

## The cards

Each template is a card with a live preview of the Magic Card. Under the name, one line holds the description, the card type (for example `custom:magic-card`), how many cards link to the template and when it was last saved. See [How linked cards are counted](../concepts/templates.md#how-linked-cards-are-counted). The card also has a tick box for exporting.

Click a card to select it and see its details. Double-click it, or press Enter, to edit it. The toolbar is described in [Panel layout](layout.md#the-toolbar).

The **Search templates** field keeps only the templates whose name, description or card type holds the text you type. When nothing matches, the tab says "No templates match your search."

Without templates the tab shows "No templates saved yet." Templates are usually created from the Magic Card editor on a dashboard, with its template bar. **New template** in the toolbar creates one here: it opens the [edit view](#edit-a-template) with an empty Magic Card.

The size pill changes how large the cards are. See [Card size](layout.md#card-size).

## Export and import

Tick the cards you want and click **Export *n* selected** to download them as `magic-card-templates.json`. With no card ticked the button says **Export all** and downloads every template. A card's More actions menu also has **Export** for that one template.

**Import** reads such a file, up to 5 MB, and saves its templates. A template whose name is already in use comes in as a copy, for example "Name (copy)", so an import never overwrites a template. Entries without a name or a card configuration are skipped. When some templates can't be saved, a message says how many came in, for example "Imported 2 of 3 templates. The others could not be saved." Linked cards are not part of the file.

## Actions

A card has two buttons and a menu:

| Action | Where | Does |
| --- | --- | --- |
| Edit | Button | Opens the [edit view](#edit-a-template) |
| Open in studio | Button | Opens the template in the Magic Card editor and goes straight into the full-screen studio. See [Open in studio](#open-in-studio). |
| View YAML | More actions | Selects the template and opens the YAML group in the details pane. See [The YAML group](#the-yaml-group). |
| Duplicate | More actions | Saves a copy under a new name. See [Duplicate](#duplicate). |
| Export | More actions | Downloads this template as a file |
| Delete | More actions | Deletes the template. Greyed out while any card links to it; hover it to see how many. |

The details pane has the same buttons in the order Edit, Open in studio, Duplicate, Export and Delete.

## The YAML group

The details pane has three groups: Details, Preview and YAML. The YAML group holds the template's configuration as YAML. Open it with its header, or choose **View YAML** from the More actions menu. **Copy** puts the YAML on the clipboard and the panel confirms "YAML copied to the clipboard". When the copy fails, a red message says "The YAML could not be copied."

The Preview group shows the live card.

-   **Magic Card templates** are previewed with the installed Magic Card. When Magic Card isn't installed or is too old, the preview shows why; see [Troubleshooting](../troubleshooting/README.md).
-   **Other card types** are previewed with Home Assistant's card helpers. Those only exist once a dashboard has been opened in the browser, so open any dashboard first if the preview says "Lovelace card helpers are unavailable until a dashboard has been opened."

## Edit a template

Editing shows two panes:

- **Template** on the left, with the **Name**, **Description** and **Card Type** fields.
- **Editor** on the right: the Magic Card editor, the same one you get on a dashboard. Its changes are captured live.

Click **Save** to store everything, or **Cancel** to close without saving. A short message confirms "Template saved".

When the template can't be saved, the edit view stays open and a red message next to the buttons says why: "Name is required.", "A template named '*name*' already exists." or the error from Home Assistant.

Changing the name renames the template. It keeps its created date. Cards that link to the old name are **not** updated: they keep `template: <old name>` in their config and stop finding the template until you change them. See [Renaming](../concepts/templates.md#renaming).

The editor comes from the installed Magic Card. When it can't be loaded, the Editor pane shows a message instead; see [Troubleshooting](../troubleshooting/README.md).

## Open in studio

**Open in studio** opens the template in the editor and straight away in the Magic Card studio, the full-screen editor with layers, a live canvas and the inspector. The studio is part of Magic Card; its own documentation is in the [Magic Card repository](https://github.com/therealmcsparrow/magic-card/tree/main/documentation/studio).

When you close the studio you're back in the edit view. Click **Save** there to store your changes.

With a Magic Card version without the studio, the template opens in the normal editor only.

## Duplicate

Duplicate asks for a name for the copy. It suggests "Name (copy)", then "Name (copy 2)" and so on when that name is taken.

The copy gets the configuration, description and card type of the original. Its created and updated dates are now, and it starts with no linked cards. A message confirms "Template duplicated".

The name can't be empty or the name of an existing template.

## Delete

Delete asks for confirmation: "Delete *name*? This action cannot be undone." A message then confirms "Template deleted".

A template that is still linked from a card can't be deleted: the action is greyed out and the integration refuses the delete as well. Remove `template: <name>` from those cards first; [How linked cards are counted](../concepts/templates.md#how-linked-cards-are-counted) explains what counts as a link.
