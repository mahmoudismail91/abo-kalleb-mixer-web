# Mixer abo Kalleb: the drawn build (state at end of Nov 2026)

Repo `mahmoudismail91/abo-kalleb-mixer-web` (public). One file app: `index.html` + `ui/` + logo files.
`main` = the drawn version. `backup/main-before-drawn-ui` = the last pre-drawing version (Nov 21).
itch.io (https://mahmoud-ismail.itch.io/al-hut-audio-mixer-abo-kalleb) is uploaded by hand: the zip must include
`ui/`. alhutmusic.com shows a back button (drawn orange arrow) only on that host.

## The sheets so far (numbering used in specs: scans/NN-name.jpg)

| # | Sheet | Became |
|---|---|---|
| 01 | controls: Master, Reverb, Delay, Pace, Master Vol, AMBIENT, mood, auto, load folder / put stuff, dice, ?⇅ box, Play + pink triangle, ■ stop, pause, SYNC + colon + purple ball, slider line + magenta tick, black & gold boxes, X ⇆ S-arrow pin square, four squares, hops, cross, 4 splotches, black dots | Labels and buttons in `ui/*.webp`; frames `box-black`, `box-gold` (straightened); slider `track` + `thumb`; drive label = splotch `s1..s4` by value; dice = Next mix; ?⇅ = how it works; squares = slices; hops = hop; cross = add layer; dot = record; ball = sync on |
| 02 | labels + green digits 0-40 + dot + % sketches, activ tracks, focus, Next mix, Pan, Speed, Record, Randomise Volumes, knobs, next, bpm line, pencil alphabet (incomplete) | `d0..d9`, `ddot`, `pct`, `colon` (from 01) → `inkNum`; labels `active`, `focus`, `nextmix`, `pan`, `speed`, `record`, `randomise`, `knobs`, `bpm`, `line` |
| 03 | living drawings: 12 gold blobs, 15 drips, 6 gold strokes, 6 wavy lines, 2 grass, 2 pencil eyes, spiral, magenta dot fields, 4 big dots, colour smudges | `ui/fx/`: scene panel. Strokes = level meter, lines = spectrum, blob boils + swells, dots shimmer, 4 dots pulse on hits, smudges glow per band, eyes = brain watching. Pads (hold): spiral = reverb throw, drips = delay throw, grass = drive burst (keys R D G) |
| 04 | black zigzag strokes over a pink creature | `ui/vol/z0..z12` volume strokes (z0 = master), `flat` (silence, unused). Pink creature, black eye, gold scribble unused |
| 05 | "Back ground": 6 trees on mounds, 6 brush birds, hanging pencil net | `ui/bg/`: trees boil along the bottom, birds flap across, net sways behind the logo |
| 06 | orange arrow/hand/eyes, "● Recording Live mix to wav", off, bpm, stepper box, ~, grey "0.70 100 0.00", Standard + crossed-out gold Standard, grey and gold face circles, brush "Pace = Faces" + faces | `ui/s6/`: back button arrow; brain eye open/closed/wide (wide = move coming); recording status; hop "off"; bpm stepper; Pace + faces (face by value, twitch on each move); mode switch faces + Standard on/off |
| 07 | full pencil alphabet + digits | Font "Al Hut Hand" (`assets/alhut-hand.font.json`) |
| 09 | paint leftovers | `ui/paint/`: faint background wash (greyblue, peach, sage only), `dab-teal` / `dab-blue` behind active controls, `plum-v` scrollbar |
| 10 | same alphabet + drop sounds ×3, mood words, pink mood ×2, pink punctuation, blue cursors, الحوت ×3 | `ui/s10/` drop flicker, mood names, mood label pair; punctuation into the font; `ui/cur/` cursors; `favicon-64/192.png` |

## Where things plug in (index.html)

- CSS tokens: `--page` (paper), `--ink`, `--pencil`. Frames: `.frame`, `.frame.gold`, `.track`, `canvas.strip`.
- Values: `inkNum(el, str)`; `pctText`, `panText`. Volume strokes: `.vol-zig` + `VOL_STROKES`.
- Animation: `makeStack`, `fx` (analyser, `fxTick`, `fxStart`, `fxRest`, pads `fxPress/fxRelease`, `FX_KEYS`),
  background `bg` (`bgBuild`, `bgTick`, `bgRun`).
- Brain (ambient mode): `MOODS`, `brain`, `think`, `chooseMove`, `nextWait`, `wild()` (steady ↔ wild slider),
  `updateBrainEye`, `paceFaceTwitch`, `moodLabelTwitch`, `showMoodWord`; status narration via `say()`
  writes the drawn mood word then text.
- Cursors: `ui/cur/*.png` + hotspots in `ui/cur/hotspots.json`; `busy()` counter around decoding.
- Tips: `#tip` line, filled from `title` attributes.
- Tests used: headless Chromium (Playwright), generated WAV library with subfolders (tones, noise,
  `beat_120bpm`), checks for page errors, brain moods, effect sends, loop stopping when idle.

## Still to draw (offer this list when he asks what's missing)

- Arabic letters for the font (file names in Arabic show a system font). Needs each letter's isolated,
  initial, medial and final forms; offer him a template page.
- Mouse: second filled arrow and the orange hand have no job yet (ask).
- Small words now in his font that could be drawings: full, add layer, reset, how it works, steady, wild,
  now, next, every loop / every 2 / every 4, ready to load files, loading.
- A loading animation (3-4 frames) for when sounds are read.
- Unused drawings available: pink creature + black eye (04), gold scribble (04), flat silence line (04),
  black and red paint blobs (09), pause bars (01), second black dot (01), "Abcde", "Io".
