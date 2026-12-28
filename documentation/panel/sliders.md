# Sliders chip

The Sliders chip of the [Library](library.md) keeps the sliders you design. A saved slider is a look: the track, fill and handle, their sizes and colours, up to four background animations, and your own drawings if you made any. It has no entity, so you can use it for any slider.

Open it with Library, then **Sliders**, or with the link `?tab=library&chip=sliders`.

## Requirements

- Magic Card 2026.12.06-beta.1 or newer. Without Magic Card the chip says "Install Magic Card to make sliders here." With an older one it says "Making sliders here needs Magic Card 2026.12.06-beta.1 or newer. Update Magic Card."
- Magic Card 2026.12.06-beta.2 or newer to make and show background animations.
- An admin account to make, change, import or delete sliders.

## Make a slider

1. Open the Library, choose **Sliders** and then **New slider**. The **New slider** button on the Home view does the same.
2. The slider builder opens over the whole window. Choose the settings on one side and watch the preview change.
3. To use your own drawing for the track, fill or handle, use **Upload SVG**, or **From Images** to take one of your library images.
4. Give the slider a name and choose **Save**. The builder stays open, so you can go on.
5. Close the builder. You are back in the Library, and the new slider is in the list.

## Change, copy or delete a slider

- **Edit** opens the slider in the builder.
- The three dots (More actions) hold **Rename**, **Duplicate**, **Export** and **Delete**. Duplicate asks for a name and opens the copy in the builder. Delete asks you to confirm.
- If someone else changed the slider while you were working on it, the builder tells you when you save. You can then save yours as a copy, so both are kept.

The previews show each slider on a made-up light, set to 60%. A preview that could not be loaded stays empty. It is tried again when you scroll it out of view and back, or open the chip again.

## Import and export

**Export all** saves all your sliders to a file, or only the ones you ticked. **Import** reads such a file and shows what is in it before anything is saved. See [Import and export](library.md#import-and-export).

## Limits

- The library holds up to 100 sliders.
- A slider can be up to 48 KiB, of which up to 32 KiB is for its drawings.
- Some drawings are refused because they can freeze the browser: a clip path with more than one shape, an `<svg>` inside the drawing, the unit `objectBoundingBox` on a mask's content or a clip path, very deeply nested groups, many uses of masks, or lines and curved shapes that are drawn more than 300 times larger than the `viewBox`. A slider already in your library is never removed because of this: it stays, and a card shows the normal part instead of that drawing. You can still export and delete it, but not rename or duplicate it until you replace the drawing. The slider builder opens it without that drawing, so saving it there removes the drawing; export the slider first if you want to keep it. The builder takes dashes out of a drawing and says so.
