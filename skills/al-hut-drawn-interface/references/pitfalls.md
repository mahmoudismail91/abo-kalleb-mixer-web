# Pitfalls (each one cost time once)

## Scans
- **Paper is clipped to white** by his scanner almost everywhere, with JPEG blocks. Real grain survives
  only in some patches: `paper_tile.py` searches for them. Don't tile a clipped patch.
- **Scanner edges**: a dark line along the top or bottom (lid edge), a grey shadow band down the left on
  some sheets (paint sheet). Use `--skip-top`, or crop/erase them; they otherwise join into "drawings".
- **Same sheet re-scanned** with additions: compare to the earlier scan (shift-aligned difference) and
  only cut the new parts.
- **Coordinates from a downscaled view are wrong.** Read boxes from `grid.py` crops shown 1:1, or from
  `find_elements.py` output (which is in full-resolution pixels). Element boxes from dilation include margin.

## Cutting
- **Neighbours bleed into boxes**: letters that touch (T bar over t, P bowl over p, G/g), dots around
  blobs, a stroke from the row above. Fix with `tight` (pieces by centre), `keep` colour, `erase`
  rectangles, or `edge_clean`. Fixed-column clipping shaves real strokes: prefer `tight`.
- **A line in another colour crossing a drawing** (pink line through black zigzags): `drop` that colour and
  `bridge` it (cut_sheet.py): gaps are filled only where the line truly crosses (stroke on two opposite
  sides within ~5 px), in the stroke's own colour. A wider fill turns whole segments of the line grey.
- **Swatches joined by a thin drip**: open the mask (erode/dilate ~5 px) to drop thin structures, then keep
  the largest piece; a rectangular cut takes a corner out of the paint.
- **Faint crayon** (smudges, light pencil digits) needs `boost`, or use the clearer copy (he often writes a
  digit or word twice; e.g. take 4/5/6 from "14", "50", "60" when the single ones are faint).

## Frames (border-image)
- A tilted drawn box smears when stretched: straighten first (`straighten_frame.py`).
- Don't put paper inside the frame image, and don't give panels their own lighter paper: it shows as
  straight-edged white strips. Frame image = line only; panel paper = the page's paper on a feathered
  `::before` (`references/web-patterns.md`).

## Font
- **potracer reads boolean masks inverted** (False = ink): trace `~mask`. Float input traces nothing.
- Descender baselines must come from the partner glyph on the same row, not from neighbours (rows tilt).
- His Y has a long tail: treat as a descender.
- Thin pencil needs ~1 px extra weight before tracing to read at 18-20 px.

## Web
- A broad rule like `button img { height: 32px; width: auto }` squashes animation frames nested in
  buttons; scope it to direct children (`button > img`).
- Top-level `const` used by code that runs at load (e.g. initial value writers placed above it) throws
  a temporal-dead-zone error and silently kills the whole script: put init calls at the end.
- Old `cursor:` declarations later in the CSS override the drawn cursors: remove them.
- `raw.githack.com/<branch>` caches; give commit-pinned links.
- Number inputs: hide the browser spinners (`appearance: textfield` + webkit spin-button none) and use
  his drawn stepper.
