# Building his handwriting font

`scripts/build_font.py SPEC.json` traces glyph bitmaps (potrace) into a CFF font with fontTools and
writes woff2 (web) + otf (installable, previews, Max). `assets/alhut-hand.font.json` is the spec of
"Al Hut Hand" (89 glyphs, ~9 KB): letters and digits from sheet 07, punctuation from sheets 02, 06
and 10, period/colon/dots from the i-dot, ! ' , from the l, brackets from a squeezed C, – _ + from
the drawn dash. Rebuilding it reproduces the live font exactly.

## Adding to it
- New marks from a new sheet: add `extra` entries (`char`, `sheet`, `box`, `place`, `ink: "color"` for
  markers, `scale` to fit, `largest` for single strokes). Places: base, cap, desc, mid, low.
- Redrawn letters: change the `glyphs` entry (sheet + box). Keep the list in writing order: a
  descender takes its baseline from the glyph before it.
- Always check `<out>.preview.png` and render a real sentence before shipping.

## Getting boxes for an alphabet sheet
`find_elements.py` with the pencil threshold finds most letters; merge pieces of one letter (i dot,
j dot, crossbars) and split pairs that touch. Upper/lower pairs written close together (Pp, Tt, Gg)
need `tight` (by stroke centre, optional max centre x) or `raw`.

## Arabic (not built yet)
Arabic needs isolated / initial / medial / final forms per letter and OpenType `init/medi/fina`
features (fontTools feaLib). Ask him to draw each letter in its four forms on a grid, plus lam-alef.
Start from his brush "الحوت" for weight and style.
