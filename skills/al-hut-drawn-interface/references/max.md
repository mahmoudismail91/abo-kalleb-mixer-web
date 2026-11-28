# Bringing the drawn look to the Max for Live device (untested: written before seeing the device)

The device lives on his PC (backup `AlHut_Mixer_Ableton_backup_2026-11-21`, zip on Google Drive
"Abo Kalleb Mixer" folder, 11 MB, over the connector's download limit: ask for the unzipped files or to
add them to the repo). Read the patch before planning.

Assets: export PNG, not webp (Max image loading is reliable with PNG). Keep the same cut-outs.

| Web piece | Max equivalent |
|---|---|
| Drawn label / static drawing | `fpic` (autofit), or `live.text` / `live.tab` with pictures for buttons |
| Toggle with off/on drawings | `pictctrl` with an image strip, or `live.text` with on/off pictures |
| Slider (line + tick) | `pictslider` (background + knob images) |
| Flicker animation | `jsui`/`v8ui` drawing frame images with mgraphics, driven by `qmetro`; or `fpic` + `read` (slower) |
| Paper surface | `fpic` behind everything (presentation mode), panels drawn as frame images |
| Handwriting text | install the .otf on the machine; set `fontname` on comments/live.text. Fonts are not embedded in an .amxd, so any other computer needs the font installed or the text drawn as images |
| Music reaction | `live.meter~`-style levels from the device's own audio, or `snapshot~`/`peakamp~` → jsui |
| Brain logic | same algorithm in `js`/`v8` (it was written self-contained for this) |

Keep it light in Max too: few images on screen, `qmetro` at 8-15 fps for flicker, stop when transport stops.
