# abo-kalleb-mixer-web

A browser-based ambient audio mixer for live track swapping and loose soundscape layering.

I built this because I wanted something simple that lets me drift through the sound recordings and samples I've collected over the years: hit **Next**, hit **Next**, swap a layer, and hear random pieces of an archive meet each other. It is a folder loader and random player at its core, and it has grown into a small generative mixing instrument.

Everything runs client-side with the Web Audio API. No install, no server, nothing is uploaded: your files stay in your browser.

- Run on itch.io: https://mahmoud-ismail.itch.io/al-hut-audio-mixer-abo-kalleb
- My website: https://www.mah-mood.com

---

## What's new in this update

- **A drawn, living background.** Scanned paper with a hanging pencil net that sways, a row of trees that boil through six drawings (faster when the music is loud), and brush-stroke birds flapping across. One light timer, paused when the tab is hidden.
- **Drawn volume strokes.** Every volume slider is a hand-drawn zigzag: inked up to the handle, faint after it, and the ink breathes with how loud that layer (or the whole mix) really is. Each layer gets its own stroke.
- **Living drawings.** A panel of hand-drawn frames flickered like loop animations and driven by the music: a level meter, a six-line spectrum, a boiling blob, shimmering dots, hit pulses, and the ambient brain's eye. Three drawings are effect pads you hold: spiral = reverb throw, drips = delay throw, grass = drive burst (keys R, D, G). One small analyser; nothing runs while stopped.
- **Everything from paper.** Paint leftovers on the background and as dabs behind whatever is switched on; hover tips as one quiet pencil line at the bottom of the screen; a plum paint stroke for the scrollbar; a blue hand-drawn mouse set (pointer, hand, open/closing hand for dragging, fine arrow on waveforms, waiting lips while loading); الحوت as the tab icon; drawn mood names; "drop sounds" flickers when you drag files in.
- **Steady ↔ wild.** One control for how the ambient brain keeps time. Steady: changes come on a regular beat you can feel coming, moods stay light, plain swaps and fades (like the first drift). Wild: free timing in clusters, deep moods, gestures and surprises. The brain's drawn eye goes wide a few seconds before every move, and the Pace face twitches when it happens.
- **My handwriting as a font.** All remaining text (status, file names, help, typed numbers) uses a font traced from my alphabet sheet (`ui/alhut-hand.woff2`, 9 KB); no web fonts are loaded.
- **A hand-drawn interface.** Every label, button, frame and slider is scanned from a page I drew by hand (in `ui/`); text without a drawing uses a handwritten font.
- **An ambient brain.** AMBIENT mode is no longer a fixed timer. It moves through moods (*settling, flowing, gathering, thinning, turning*), each with its own pace, fade lengths, number of layers and darker or brighter filter tide. Its timing is skewed and clustered: a few moves close together, then long still stretches.
- **It listens.** It measures the live mix (loudness, how hard the limiter works, brightness) and gets to know each sound the first time it plays (loudness, brightness, how busy it is; remembered between sessions). It lets go when the mix gets thick, invites what's missing and avoids near-twins.
- **New gestures**: bring one layer forward, hush everything around one or two, wander to another moment inside a sound, or just listen.
- **It learns from you**: layers you touch stay longer; a sound you swap or kill right after it arrives makes its folder step back.
- **Pace** (was *Drift Every*) sets roughly how often it moves.
- Removed: Folder Roles settings and Snapshots, to keep the instrument simple.

Earlier: slices and hop, tempo sync, waveform strips, hold/reverse/re-slice per layer, master reverb/delay/drive with a limiter, a recorder that captures on the audio thread, drag and drop, keyboard shortcuts, folder-first picking with Focus.

---

## How it works

1. **Load your sounds.** Use *Load Music Folder*, *Load Files*, or drop files/folders onto the page (mp3, wav, flac, ogg, m4a, aac, aiff, opus, webm).
2. **Press PLAY.** A few random files (1 to 6, chosen by probability) start looping together, each from a random point. **NEXT MIX** rolls a new combination. A shuffle-bag per folder means every file is heard once before any repeats.
3. **Shape it live.** Everything keeps playing while you tweak.

### Modes

| Control | What it does |
|---|---|
| **STANDARD** | Holds the current combination until you change it. |
| **AMBIENT** | Hands the mix to the brain (below). Each layer also slowly breathes in volume, pan and filter. |
| **Pace** | Roughly how often the brain makes a move (10 to 60 s). Its mood stretches and squeezes this. |
| **Focus** | How the next sounds are picked: low jumps across the whole library, high stays close (same folder, same session as what's playing). It wanders a little by itself; in AMBIENT the mood leans it in or out. |
| **Loops: FULL / SLICES** | FULL loops whole files. SLICES loops short pieces. |
| **Hop** | In SLICES mode, every slice jumps to a new random spot of its file every 1, 2 or 4 loops. |
| **Sync** | Locks layers to one tempo grid. Give a file a BPM by putting it in the name (`beat_120bpm.wav`) or typing it in the layer's BPM box. Files without a BPM float freely. A 70 BPM loop plays as 140 inside a 140 mix. |

### Per layer

- 📌 **Hold**: the brain, hop and Next Mix leave this layer alone.
- 🔄 **Swap** it for a fresh random file without stopping the mix.
- ✂ **Cut** a new loop slice from the file.
- ⇆ **Reverse** it.
- ✕ **Fade it out.**
- Volume, pan and speed knobs; **Add Layer** brings in one more.

### Master section

Master volume, **Reverb**, **Delay** and **Drive**. Signal path:

```
tracks -> master gain -> auto trim -> drive -+-> dry ---------+
                                             +-> delay <-> fb +-> limiter -> safety clip -> speakers (+ recorder)
                                             +-> reverb ------+
```

### The ambient brain

| Mood | Feels like | Layers | Moves it likes |
|---|---|---|---|
| **settling** | slow, darker, stays close | 2-3 | listening, wandering inside sounds, bringing one forward |
| **flowing** | the stream | 3-4 | swapping, a bit of everything |
| **gathering** | brighter, filling up | 4-6 | inviting new sounds |
| **thinning** | breathing out | 1-2 | letting go, hushing around one sound |
| **turning** | a quick change of scene, jumps far | 2-4 | swaps in fast succession |

Which layer leaves depends on how long it has been there for its own life span, whether it clashes with another sound in the same register, and how thick the mix is. Which sound comes in: it looks at a few candidates and leans to the one that fills what the mix is missing. Sounds it has never heard get a curiosity bonus. The status line tells you what it's doing ("settling · pad3 comes forward").

### Recording

**RECORD (WAV)** captures the live master output to a 16-bit stereo WAV with a custom metadata header and downloads it when you stop.

### Keyboard

`P` play/stop · `N` next mix · `M` switch mode · hold `R` reverb throw, `D` delay throw, `G` drive burst

---

## Running it

Just open `index.html` in a modern browser (Chrome, Edge, Firefox), or use the itch.io link above. Keep `mixerabokalleb_logo.*` and the `ui/` folder next to it.

Note: when opened straight from disk some browsers can't use AudioWorklet; the recorder falls back to a ScriptProcessor automatically.

## License

See [LICENSE](LICENSE).
