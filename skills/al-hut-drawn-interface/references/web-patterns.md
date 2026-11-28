# Web patterns (tested in the Mixer abo Kalleb build)

Copy these; they are the versions that survived his feedback. Paths assume `ui/` next to `index.html`.

## Contents
1. Paper and frames
2. Font
3. Drawn buttons, toggles, switches
4. Sliders, stepper, digits
5. Flicker animation (frame stacks)
6. Music-reactive drawings
7. Drawn background layer
8. Volume strokes
9. Cursors, hover tips, scrollbar, selection
10. Keeping it light

## 1. Paper and frames

One paper everywhere; frames are only the drawn line; the panel's paper fades toward the line.

```css
:root { --page: linear-gradient(rgba(120,96,60,.08), rgba(120,96,60,.08)), url('ui/paper.webp'); }
body { background: var(--page); }
.frame {
  border-style: solid; border-color: transparent;
  border-width: 11px 14px 11px 14px;
  border-image: url('ui/box-black.webp') 19 25 18 24 / 11px 14px 11px 14px stretch;   /* values from straighten_frame.py */
  padding: 10px 12px; position: relative; isolation: isolate;
}
.frame::before {               /* same paper as the page, feathered: nothing behind is ever cut straight */
  content: ''; position: absolute; inset: -6px; z-index: -1; background: var(--page); --feather: 22px;
  -webkit-mask-image: linear-gradient(to right, transparent, #000 var(--feather), #000 calc(100% - var(--feather)), transparent),
                      linear-gradient(to bottom, transparent, #000 var(--feather), #000 calc(100% - var(--feather)), transparent);
  -webkit-mask-composite: source-in;
  mask-image: linear-gradient(to right, transparent, #000 var(--feather), #000 calc(100% - var(--feather)), transparent),
              linear-gradient(to bottom, transparent, #000 var(--feather), #000 calc(100% - var(--feather)), transparent);
  mask-composite: intersect;
}
.track { /* nested boxes inside a panel: just the line, no background */
  border-style: solid; border-color: transparent; border-width: 12px 14px 11px 15px;
  border-image: url('ui/box-gold.webp') 22 25 19 26 / 12px 14px 11px 15px stretch;
}
canvas.strip { border-style: solid; border-color: transparent; border-width: 5px 6px;
  border-image: url('ui/box-black.webp') 19 25 18 24 / 5px 6px stretch; }   /* canvas: no fill, paper shows through */
```
Canvas drawn inside a frame: map pointer positions inside the border (`strip.clientLeft`).

## 2. Font

```css
@font-face { font-family: 'Al Hut Hand'; src: url('ui/alhut-hand.woff2') format('woff2'); font-display: swap; }
body { font-family: 'Al Hut Hand', cursive; font-size: 20px; }
```
```html
<link rel="preload" href="ui/alhut-hand.woff2" as="font" type="font/woff2" crossorigin>
```
No Google/web fonts. Characters missing from his font fall back to the system's cursive; avoid them in
text you write (write "and", not "&", unless & is in the font). Title: plain text, no emoji; favicon from
a drawing (64 and 192 px PNG).

## 3. Drawn buttons, toggles, switches

```css
button, .ink-btn { font: inherit; color: inherit; background: none; border: 0; padding: 4px 6px;
  display: inline-flex; align-items: center; gap: 8px; transition: transform .12s; }
button:hover, .ink-btn:hover { transform: rotate(-2deg) scale(1.05); }
button:active { transform: scale(.95); }
button, .ink-btn, select, input { outline: none; }
button:focus-visible, .ink-btn:has(input:focus-visible) { transform: rotate(-3deg) scale(1.08); } /* no boxes */
.ink-btn > img, button > img { display: block; width: auto; height: 32px; }  /* direct children only! */
.toggle img { opacity: .35; } .toggle.btn-on img { opacity: 1; }
.switch .opt { opacity: .35; } .switch .opt.on { opacity: 1; }
.switch .opt.on, .toggle.btn-on { background: url('ui/paint/dab-teal.webp') center / 100% 100% no-repeat; } /* very faint */
input[type="file"] { position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none; }
```
File inputs sit inside a `<label class="ink-btn">` holding the drawing. A switch with a drawn off-word:
two images in the option, show the crossed-out one when off. Replace `<select>` with a button that
cycles values (the native dropdown can't be drawn).

## 4. Sliders, stepper, digits

```css
input[type="range"] { -webkit-appearance: none; appearance: none; width: 130px; height: 30px; margin: 0;
  background: url('ui/track.webp') center / 100% 11px no-repeat; touch-action: pan-y; }
input[type="range"]::-webkit-slider-runnable-track { height: 30px; background: transparent; }
input[type="range"]::-webkit-slider-thumb { -webkit-appearance: none; width: 13px; height: 30px; border: 0;
  background: url('ui/thumb.webp') center / contain no-repeat; }
input[type="range"]::-moz-range-track { height: 30px; background: transparent; }
input[type="range"]::-moz-range-thumb { width: 13px; height: 30px; border: 0; border-radius: 0;
  background: url('ui/thumb.webp') center / contain no-repeat; }
input[type="number"] { appearance: textfield; -moz-appearance: textfield; border: 0;
  background: url('ui/line.webp') left bottom / 100% 4px no-repeat; }        /* his drawn pencil line */
input[type="number"]::-webkit-inner-spin-button, input[type="number"]::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
input.bpm:placeholder-shown { background: url('ui/auto.webp') left 2px center / auto 68% no-repeat,
  url('ui/line.webp') left bottom / 100% 4px no-repeat; }                    /* empty = his drawn "auto" */
```
Drawn stepper: a button with the drawing next to the input; top half +1, bottom half −1, then
dispatch `change`.

Digits: write values with his drawn digits, each keeping its drawn height.
```js
const DIGIT_H = [46, 67, 62, 65, 57, 66, 68, 66, 65, 62];      // drawn heights of 0..9
function inkNum(el, str) {
  str = String(str); if (!el || el._ink === str) return;       // only touch the DOM when it changes
  el._ink = str; el.classList.add('ink-num'); el.textContent = '';
  for (const ch of str) {
    const img = document.createElement('img'); img.alt = ch;
    if (ch >= '0' && ch <= '9') { img.src = `ui/d${ch}.webp`; img.style.height = (DIGIT_H[ch] / 64).toFixed(2) + 'em'; }
    else if (ch === '.') { img.src = 'ui/ddot.webp'; img.className = 'dot'; }
    else if (ch === '%') { img.src = 'ui/pct.webp'; img.className = 'pct'; }
    else if (ch === ':') { img.src = 'ui/colon.webp'; img.className = 'colon'; }
    else { el.appendChild(document.createTextNode(ch)); continue; }
    el.appendChild(img);
  }
}
```
```css
.ink-num { display: inline-flex; align-items: flex-end; height: 1.15em; vertical-align: -.2em; white-space: pre; }
.ink-num img { display: block; width: auto; margin: 0 -.03em; }
.ink-num img.dot { height: .3em; } .ink-num img.pct { height: .85em; } .ink-num img.colon { height: .75em; }
```
Never clear such an element with `innerText = ''` (the `_ink` cache then skips the next write); call `inkNum(el, '')`.

## 5. Flicker animation (frame stacks)

Similar drawings stacked in one grid cell, one visible, swapped a few times a second, jumping to a
*different* frame each time (like redrawn boil frames).
```css
.stack { display: grid; place-items: center; }                 /* place-items: end center for things that stand */
.stack > img { grid-area: 1 / 1; visibility: hidden; display: block; height: auto; }
.stack > img.on { visibility: visible; }
```
```js
function makeStack(el) {
  const frames = [...el.children]; frames[0].classList.add('on');
  return { frames, i: 0, acc: 0,
    step() { frames[this.i].classList.remove('on');
             this.i = (this.i + 1 + Math.floor(Math.random() * (frames.length - 1))) % frames.length;
             frames[this.i].classList.add('on'); },
    run(fps, dt) { if (reducedMotion || fps <= 0) return; this.acc += dt * fps;
                   if (this.acc >= 1) { this.acc = 0; this.step(); } } };
}
```
Give images `width`/`height` attributes from `sizes.json` × a scale so each frame keeps its drawn size.
Typical rates: boil 2-4 fps, flapping 5-8 fps, hold-to-trigger pads 12 fps easing to 0 over the tail.

## 6. Music-reactive drawings

One `AnalyserNode` on the final output (fftSize 256, smoothing .55, min/max dB −90/−25), read about
30 times a second inside a single `requestAnimationFrame` loop that runs only while playing (or while
an effect tail is still sounding), then stops and resets the drawings.
- loudness: RMS of `getFloatTimeDomainData`, map −42…−6 dB to 0…1; follow fast up (0.6), slow down (0.15)
- bands: average `getByteFrequencyData` over 40-250 / 250-2500 / 2500-12000 Hz, or 6 log bands
- hits: low band jumps above 1.35× its running average + 0.03, at most every 180 ms
Map them to: a level meter (stacked strokes lit from the bottom), a spectrum (lines `scaleY` from the
bottom), boil speed and size (`scale`), dot fields' opacity, a pulse on hits. Only write a style when
the value changed. Per-layer meters: one tiny analyser per layer on its fade gain.

## 7. Drawn background layer

```css
#bg { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none; }
#bg .paint { position: absolute; mix-blend-mode: multiply; opacity: .2; filter: saturate(.55); } /* faint, at the corners */
#bg .net { position: absolute; left: 50%; top: -12px; width: min(1250px, 118vw); translate: -50% 0; opacity: .6;
  transform-origin: 50% 0; animation: sway 13s ease-in-out infinite alternate; }
@keyframes sway { from { rotate: -.7deg } to { rotate: .7deg } }
.bg-bird { position: absolute; left: 0; animation: fly var(--dur) linear infinite; animation-delay: var(--delay); }
@keyframes fly { from { transform: translateX(-14vw) } to { transform: translateX(112vw) } }
@media (prefers-reduced-motion: reduce) { #bg .net, .bg-bird { animation: none; } }
```
Trees: one stack per tree, spread along the bottom (count ≈ width/175, random size .8-1.25, opacity
.55-.95, random start frame and fps). Birds: a stack of flapping frames inside an element that drifts
across (CSS) and bobs. One `setInterval(…, 100)` swaps frames; pause it on `visibilitychange` (hidden)
and under reduced motion; rebuild trees on resize. Tie boil speed to loudness while playing.

## 8. Volume strokes

The slider track is one of his zigzag strokes: inked up to the handle, faint after it; the inked part
breathes with that layer's real level.
```css
.vol-zig { position: relative; display: block; width: 130px; height: 38px; --v: .7; --lv: 1; }
.vol-zig::before, .vol-zig::after { content: ''; position: absolute; inset: 2px 0; pointer-events: none;
  background: var(--zig) center / 100% 100% no-repeat; }
.vol-zig::before { opacity: .2; }
.vol-zig::after { clip-path: inset(0 calc((1 - var(--v)) * 100%) 0 0); transform: scaleY(var(--lv)); }
.vol-zig input[type="range"] { position: relative; z-index: 1; width: 100%; height: 38px; background: none; }
```
Set `--zig: url(...)` per layer (rotate through the strokes), `--v` from the value, `--lv` = 0.5 + level × 0.7.

## 9. Cursors, hover tips, scrollbar, selection

```css
html, body { cursor: url('ui/cur/arrow.png') 11 1, default; }
button, label, a, summary, .ink-btn, .stepper { cursor: url('ui/cur/point.png') 22 1, pointer; }
input[type="range"], .pad { cursor: url('ui/cur/grab.png') 16 16, grab; }
input[type="range"]:active, .pad:active { cursor: url('ui/cur/grabbing.png') 16 16, grabbing; }
canvas.strip { cursor: url('ui/cur/precise.png') 16 1, crosshair; }
body.busy, body.busy * { cursor: url('ui/cur/wait.png') 16 16, progress !important; }
::selection { background: rgba(184,134,46,.3); color: inherit; }
html { scrollbar-color: #5c1838 transparent; scrollbar-width: thin; }
::-webkit-scrollbar { width: 12px; } ::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: url('ui/paint/plum-v.webp') center / 100% 100% no-repeat; }
```
Hotspots come from `make_cursor.py`. Remove every other `cursor:` rule (later rules override these).
`body.busy` is toggled by a counter around file decoding (try/finally).

Hover tips (he rejected a bubble): move `title` into `data-tip` on first hover (kills the browser
tooltip) and show it lowercase in one fixed line at the bottom of the screen:
```css
#tip { position: fixed; left: 50%; bottom: 12px; translate: -50% 0; pointer-events: none; text-align: center;
  max-width: min(640px, 92vw); font-size: 18px; color: var(--pencil);
  text-shadow: 0 0 6px #f6f2e8, 0 0 12px #f6f2e8; opacity: 0; transition: opacity .25s; }
#tip.show { opacity: 1; }
```
Skip touch pointers; hide on `pointerdown` and when the pointer leaves the element.

## 10. Keeping it light

- webp for everything (≈2-30 KB per drawing); the whole drawn UI of the mixer is ≈2 MB incl. background.
- Frame swaps (`visibility`), `transform`, `opacity` only; no per-frame layout or canvas redraws of
  the drawings.
- One rAF loop for music reaction (stops when idle), one 100 ms timer for the background (pauses when
  hidden). Check in a test that the loop id is 0 a few seconds after stopping.
- Respect `prefers-reduced-motion`: no flicker, no drifting, meters still work.
