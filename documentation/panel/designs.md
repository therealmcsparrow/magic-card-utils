# My designs

The My designs chip of the [Library](library.md) keeps the sliders, buttons and gauges you design. A saved design is a look. It has no entity, so you can use it for any module of that kind.

| Type | What a design holds | Link |
| --- | --- | --- |
| Sliders | The track, fill and handle, their sizes and colours, up to four background animations, and your own drawings | `?tab=library&chip=sliders` |
| Buttons | The style, icon and design of the button, a look per state, and what happens after a tap | `?tab=library&chip=buttons` |
| Gauges | The shape and arc, colour ranges, needle, tick marks and value | `?tab=library&chip=gauges` |

Open it with Library, then **My designs**, and pick a type. My designs opens on the type you used last. Sliders you saved before are under Sliders, with the same names.

## Requirements

- Magic Card 2026.12.06-beta.1 or newer. Without Magic Card the chip says "Install Magic Card to make designs here." With an older one it says which version you need.
- Magic Card 2026.12.06-beta.3 or newer for buttons and gauges.
- Magic Card 2026.12.06-beta.2 or newer to make and show background animations.
- An admin account to make, change, import or delete designs.

## Make a design

1. Open the Library, choose **My designs**, pick a type, and then **New slider**, **New button** or **New gauge**. The **New slider** button on the Home view opens a new slider directly.
2. The Design studio opens over the whole window. Choose the settings on one side and watch the preview change.
3. For a slider, to use your own drawing for the track, fill or handle, use **Upload SVG**, or **From Images** to take one of your library images.
4. Give the design a name and choose **Save**. The studio stays open, so you can go on.
5. Close the studio. You are back in the Library, and the new design is in the list.

The [Design studio](https://github.com/therealmcsparrow/magic-card/blob/main/documentation/design-studio/README.md) page of Magic Card explains every type.

## Change, copy or delete a design

- **Edit** opens the design in the studio.
- The three dots (More actions) hold **Rename**, **Duplicate**, **Export** and **Delete**. Duplicate asks for a name and opens the copy in the studio. Delete asks you to confirm.
- If someone else changed the design while you were working on it, the studio tells you when you save. You can then save yours as a copy, so both are kept.

The previews show each design on a made-up entity. A preview that could not be loaded stays empty. It is tried again when you scroll it out of view and back, or open the chip again.

## Import and export

**Export all** saves all designs of the chosen type to a file, or only the ones you ticked. **Import** reads such a file and shows what is in it before anything is saved. See [Import and export](library.md#import-and-export).

## Limits

- The library holds up to 100 sliders, and up to 100 buttons and gauges together.
- A button or gauge can be up to 16 KiB.
- A slider can be up to 48 KiB, of which up to 32 KiB is for its drawings.
- Some drawings are refused because they can freeze the browser: a clip path with more than one shape, an `<svg>` inside the drawing, the unit `objectBoundingBox` on a mask's content or a clip path, very deeply nested groups, many uses of masks, or lines and curved shapes that are drawn more than 300 times larger than the `viewBox`. A slider already in your library is never removed because of this: it stays, and a card shows the normal part instead of that drawing. You can still export and delete it, but not rename or duplicate it until you replace the drawing. The Design studio opens it without that drawing, so saving it there removes the drawing; export the slider first if you want to keep it. The studio takes dashes out of a drawing and says so.
