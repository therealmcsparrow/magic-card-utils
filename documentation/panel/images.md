# Images chip

The Images chip of the [Library](library.md) lists the image library. A library image is a drawing made in the Magic Card image editor. Dashboards show it in an image module or as a background layer. The Magic Card documentation has a section on library images (documentation/images).

Images used to have their own tab. Open them now with the Images chip in the Library, or with the link `?tab=images`, which opens that chip.

Images are stored in Home Assistant, not in your dashboard YAML. Export all keeps a backup. The chip says so under the list.

## Requirements

- Magic Card 2026.11.04 or newer. The Images chip says "Install Magic Card to draw images here." when Magic Card is missing, and "Drawing images here needs Magic Card 2026.11.04 or newer. Update Magic Card." when it is too old.
- Magic Card Utils is installed the same way as Magic Card.

## Who can do what

- Everyone who can log in to Home Assistant can see the images on a dashboard and can open an image in the editor.
- Only administrators can create, change, rename, delete or import images. A non-administrator who opens an image gets the editor in view-only mode, with the message "You can look at this image but not change it. Ask an administrator." If a non-administrator tries to create an image, the message is "Only administrators can create or change images."

## Create an image

1. Open the Library, choose the Images chip and then New image. On the Home tab, **New image** goes straight to the editor.
2. Choose a canvas size and Create. The Magic Card documentation describes each option under "The image editor".
3. Draw, then choose Save. The first save asks for a name.

## Export all images

The Export all images button saves every library image to a file on your device. The button shows "Export all" until the image support has loaded.

Export files contain your drawings and may contain entity names from bindings. Check a file before you share it. The Magic Card documentation has the privacy note for library images.

## Limits

- An image can be up to 1 MiB. That counts the drawing, its bindings and its animation together.
- An image that would freeze the page is refused when it is saved or imported, and the message says why. That happens with a very large number of dashes in dashed lines, with masks and clip paths that take too long to draw, or with shapes drawn far larger than the image, such as a curved shape of hundreds of times its size. Ordinary dashed lines are fine, and so are thin dividers and wide banners. An image that is already in the library stays there and is still shown, but saving, renaming or duplicating it gives the same message. You can still export it.
- An image that is only slow to draw is not refused. Magic Card shows a warning when you save or import it.
- The library has no limit on the number of images or on its total size.
