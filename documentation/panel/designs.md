# My designs

The My designs chip of the [Library](library.md) keeps the looks you design: sliders, buttons, gauges, bars, graphs, clocks, weather, forecasts, separators and lights. A saved design is a look. It has no entity, so you can use it for any module of that kind.

| Type | What a design holds | Link |
| --- | --- | --- |
| Sliders | The track, fill and handle, their sizes and colours, up to four background animations, and your own drawings | `?tab=library&chip=sliders` |
| Buttons | The style, icon and design of the button, a look per state, and what happens after a tap | `?tab=library&chip=buttons` |
| Gauges | The shape and arc, colour ranges, needle, tick marks and value | `?tab=library&chip=gauges` |
| Bars | Thickness, colours, direction, colour ranges and whether the value shows | `?tab=library&chip=bars` |
| Graphs | Line and fill, points and labels | `?tab=library&chip=graphs` |
| Clocks | Whether seconds and the date show, and the date format | `?tab=library&chip=clocks` |
| Weather | Animated icons, what is shown and the number of days in the forecast | `?tab=library&chip=weather` |
| Forecasts | Animated icons, the number of forecasts and what is shown | `?tab=library&chip=forecasts` |
| Separators | Line style, colour, thickness and direction | `?tab=library&chip=separators` |
| Lights | Layout, controls, sliders, swatches and what is shown | `?tab=library&chip=lights` |

Every type also holds its design settings, the parts you moved or restyled and your own layers. A design of one type is only offered for modules of that type. It keeps no entity, range, hours or forecast type: those stay as they are on the card.

Open it with Library, then **My designs**, and pick a type. My designs opens on the type you used last. Sliders you saved before are under Sliders, with the same names.

## Requirements

- Magic Card 2026.12.06-beta.1 or newer. Without Magic Card the chip says "Install Magic Card to make designs here." With an older one it says which version you need.
- Magic Card 2026.12.06-beta.3 or newer for all other types.
- Magic Card 2026.12.06-beta.2 or newer to make and show background animations.
- An admin account to make, change, import or delete designs.

## Make a design

1. Open the Library, choose **My designs**, pick a type, and then the New button of that type, such as **New bar**. The New buttons on the Home view open the studio directly.
2. The Design studio opens over the whole window. Choose the settings on one side and watch the preview change.
3. For a slider, to use your own drawing for the track, fill or handle, use **Choose image** and pick one of the images in the Library. Add your own SVG files on the Images tab first.
4. Give the design a name and choose **Save**. The studio stays open, so you can go on.
5. Close the studio. You are back in the Library, and the new design is in the list.

The [Design studio](https://github.com/therealmcsparrow/magic-card/blob/main/documentation/design-studio/README.md) page of Magic Card explains every type.

## Change, copy or delete a design

- **Edit** opens the design in the studio.
- The three dots (More actions) hold **Rename**, **Duplicate**, **Export** and **Delete**. Duplicate asks for a name and opens the copy in the studio. Delete asks you to confirm.
- If someone else changed the design while you were working on it, the studio tells you when you save. You can then save yours as a copy, so both are kept.

The previews show each design on a made-up entity. Graphs, weather, forecasts and lights use made-up readings, and nothing is asked from your home. A preview that could not be loaded stays empty. It is tried again when you scroll it out of view and back, or open the chip again.

## Import and export

**Export all** saves all designs of the chosen type to a file, or only the ones you ticked. **Import** reads such a file and shows what is in it before anything is saved. See [Import and export](library.md#import-and-export).

## Limits

- The library holds up to 100 sliders, and up to 100 designs of all other types together.
- A design of any other type can be up to 48 KiB.
- A slider can be up to 80 KiB, of which up to 32 KiB is for its drawings.
- Some drawings are refused because they can freeze the browser: a clip path with more than one shape, an `<svg>` inside the drawing, the unit `objectBoundingBox` on a mask's content or a clip path, very deeply nested groups, many uses of masks, or lines and curved shapes that are drawn more than 300 times larger than the `viewBox`. A slider already in your library is never removed because of this: it stays, and a card shows the normal part instead of that drawing. You can still export and delete it, but not rename or duplicate it until you replace the drawing. The Design studio opens it without that drawing, so saving it there removes the drawing; export the slider first if you want to keep it. The studio takes dashes out of a drawing and says so.
