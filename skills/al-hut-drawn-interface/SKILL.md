---
name: al-hut-drawn-interface
description: "Use whenever Al Hut (Mahmoud Ismail) sends scanned or photographed drawing sheets, paint leftovers or handwriting meant for an interface: turning them into labels, buttons, panel frames, sliders, cursors, digits, a handwriting font, paper texture, frame-by-frame animations or a drawn background for his web apps (Mixer abo Kalleb / AL HUT Audio Mixer, alhutmusic.com) or his Max for Live device. Also use when he asks to replace computer fonts or system-looking parts with his drawings, what else he should draw, or to bring the drawn look to another project, even if he only says 'here is another sheet' or 'use these for the interface'. Not for GIF/MP4 loops from drawings (al-hut-flicker-loops) or line-boil videos."
---

# Al Hut drawn interface (paper sheets → interface)

Mahmoud draws interface parts by hand on paper (markers, pencil, brush, crayon, paint), scans them,
and wants the software to look like it was made from that paper: no computer fonts, no system
widgets, no flat white, no ruler-straight edges. This skill turns each sheet into clean cut-outs
and wires them into the interface, quickly and the same way every time. The drawing is his;
everything after the scan is scripted so results are repeatable and he can keep sending sheets.

The first full build (10 sheets, Nov 2026) is the Mixer abo Kalleb web app,
repo `mahmoudismail91/abo-kalleb-mixer-web`. Read `references/mixer-map.md` before touching it:
it lists every sheet, every asset in `ui/`, where each is used, and the code hooks.

## His taste (read `references/taste.md` once; it is short and every rule came from his feedback)

- Everything from paper. If a part has no drawing yet, use his handwriting font, never a system font,
  and tell him it is waiting for a drawing.
- No straight paper edges, no flat white panels, no highlight boxes, no bubbles. Drawn lines mark
  areas; the paper is one continuous scanned paper.
- Keep his drawings as drawn: proportions, wobble, colour, texture. Remove only the tilt that stops a
  frame from stretching.
- Calm: colour (paint, smudges) stays faint and at the edges; animation is light and stops when idle.
- Lowercase reads best in his handwriting for small text.

## Setup (once per session)

`pip install numpy scipy pillow potracer fonttools brotli` (the scripts run from anywhere; they import
`scripts/inklib.py` from their own folder). Playwright + Chromium are preinstalled in cloud sessions.
His scans arrive as chat images; copy them to `scans/NN-name.jpg` in a scratch folder so specs can
point at them, and keep the numbering from `references/mixer-map.md`.

## Workflow for a new sheet

### 1. Look, inventory, map each drawing to a job

```bash
python scripts/find_elements.py SHEET.jpg overview.png             # boxes + labelled overview
python scripts/find_elements.py SHEET.jpg ov_pink.png --color pink  # one ink colour only
python scripts/grid.py SHEET.jpg X0 Y0 X1 Y1 zoom.png               # exact coordinates
```

View the overview and zooms yourself (Read the PNG). Keep grid crops under ~900 px wide so they show
1:1; a label sits just below/right of its line. Then decide what each drawing is for. Sheets mix
three kinds of things, and he often doesn't say which is which:

| He drew | Usually means |
|---|---|
| A word that matches a control (Reverb, Pace, Record, off, bpm) | That label, replacing the font text |
| Several similar drawings (12 blobs, 6 trees, 2 eyes) | Frames of one flicker animation, stacked in one place |
| A row of growing marks (4 splotches, 6 strokes) | A value indicator (more = louder / dirtier) or a meter |
| Zigzags, waves | Volume / level symbols |
| Arrows and hands | Mouse cursors (arrow, pointing hand, open hand, grabbing hand), back button |
| Boxes | Panel and track frames |
| Alphabet + digits + punctuation | A font (`scripts/build_font.py`) |
| Crossed-out word next to the plain word | The off / on states of a switch |
| Faces, eyes, mouths | Characters for the ambient brain or a setting (Pace = faces) |
| Paint leftovers | Background wash, dabs behind active controls; keep them faint |
| A word written several times | Flicker frames of that word (e.g. "drop sounds" ×3) |
| His notes ("favicon", "Back ground", "Pace = Faces") | Instructions to you, not assets |

Act on clear ones. For the unclear ones, make a sensible guess, build it, and list the guesses
plainly in your reply so he can redirect ("I used the dice for Next mix — tell me if it was for
something else"). Asking first only stalls him; he answers by sending the next sheet.

### 2. Cut

Write a small JSON spec (format in the header of `scripts/cut_sheet.py`) and run it:

```bash
python scripts/cut_sheet.py spec.json      # images + sizes.json + contact sheet
```

Look at the contact sheet every time. Typical fixes (all are spec options): a neighbour's stroke in
the box → `keep` its colour, `tight`, `erase`, or `edge_clean`; a second colour crossing →
`drop`; specks → `largest` / `min_frac`; faint crayon → `boost`. See `references/pitfalls.md`
for the cases that cost time before (touching letters, a pink line through black zigzags,
paint swatches joined by a drip, scanner shadow at the left edge).

Sizes: labels ~70-140 px tall, small icons ~70, frames full size, animation frames 0.4-0.6× scan,
cursors via `make_cursor.py`. Use webp for the web (small), png for cursors and for Max.

### 3. Special builds

- **Panel / track frames**: cut the box with `keep` its colour and `largest`, then
  `python scripts/straighten_frame.py box.png box.webp` → prints the `border-image` values.
- **Paper**: `python scripts/paper_tile.py paper.webp SHEETS...` picks the blank patch that kept
  real grain (his scanner clips most paper to white) and makes a seamless tile.
- **Font**: `python scripts/build_font.py spec.json` (`references/font.md`;
  `assets/alhut-hand.font.json` rebuilds his current font "Al Hut Hand" from the alphabet sheet
  plus punctuation from other sheets). Check `<out>.preview.png`. To add letters or punctuation he
  draws later, add entries to that spec and rebuild, don't start over.
- **Cursors**: `python scripts/make_cursor.py hand.png point.png --hotspot top` (tip/finger) or
  `--hotspot center` (grab, grabbing, waiting). PNG, 32 px.
- **Digits for values**: cut 0-9 + dot (+ colon, %) and write values with `inkNum`
  (`references/web-patterns.md`), each digit keeping its drawn size.

### 4. Wire it in

Use the patterns in `references/web-patterns.md` (they are the tested versions):
line-only frames over shared paper with a feathered panel edge, frame stacks for flicker
animations, drawn toggles (faint off, full ink + faint paint dab on), drawn sliders, drawn
stepper, drawn digits, volume strokes, music-reactive drawings from one analyser, the animated
drawn background, cursors, hover tips as one quiet line, the font with no web-font fallback.

For the mixer, `references/mixer-map.md` says exactly where each kind of asset plugs in. For a Max
device, see `references/max.md`.

### 5. Check before showing him

- Run the page headless (Playwright + Chromium are preinstalled; serve with `python3 -m http.server`),
  load a folder of generated test WAVs, play in both modes, and fail on any page error.
- Screenshot desktop (≈1100-1440 px) and phone (390 px) and look at them yourself: cut quality,
  stray bits, straight edges, white areas, layout overflow.
- Check that idle stays idle (animation loops stop when nothing plays).
- Commit on the working branch, push, and give him a commit-pinned test link, which never serves a
  stale cache: `https://raw.githack.com/<owner>/<repo>/<full-commit-sha>/index.html`.
  Branch links on raw.githack cache for a while; he has hit that.
- Reply with: what each drawing became, the guesses you made, what is still not from paper
  and what he could draw next (see "Still to draw" in `references/mixer-map.md`).

## When he gives feedback

He reacts to how it looks and feels ("seem not organic", "too distracting", "I don't like the
bubble and font of it"). Find the concrete cause in a close-up screenshot (deviceScaleFactor 2,
clip to the area) before changing anything, then fix that cause, not a guess. Past examples are in
`references/taste.md`. When he says he is happy, offer to push to main and keep the previous main as a
backup branch (he asked for exactly that once).
