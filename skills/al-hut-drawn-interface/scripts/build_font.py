#!/usr/bin/env python3
"""Build a real font (woff2 + otf) from a handwritten alphabet sheet.

    python build_font.py SPEC.json

SPEC.json (see references/font.md for the full example used for "Al Hut Hand"):
{
  "family": "Al Hut Hand",
  "out": "ui/alhut-hand.woff2",            # web font; an .otf is written next to it for previews
  "sheet": "scans/alphabet.jpg",
  "threshold": 190, "skip_top": 40,        # pencil darker than this is ink; ignore scanner lid edge
  "glyphs": [                              # IN WRITING ORDER: a descender's baseline is taken from the
    ["A", [135,185,197,257]],              # glyph just before it (G for g, X for Y ...), same row
    ["P", [232,513,289,606], "tight", 276],   # tight: pieces whose centre is in the box (+ optional max centre x)
    ["G", [1181,163,1239,268], "raw"],         # raw: plain clip to the box (letters that are one merged stroke)
    ...
  ],
  "descenders": "gjpqyY",
  "cap": "H", "xheight": "x",
  "derive": {"dot": "i", "stick": "l", "paren": "C"},   # . : · … ! ' , ( ) made from these letters
  "extra": [                               # marks from any sheet
    {"char": "-", "sheet": "scans/s2.jpg", "box": [993,340,1260,364], "scale": [0.16, 0.8], "place": "mid", "largest": true},
    {"char": "?", "sheet": "scans/s10.jpg", "box": [881,946,920,1052], "place": "base", "ink": "color"}
  ],
  "weight": 1,                              # extra pixels of stroke (pencil is thin; 1 reads well at 18-20px)
  "test": "The quick brown fox · 120 bpm ~20s"
}
place: base = sits on the baseline, cap = top at cap height (quotes), desc = dips below (;),
       mid = centred on half the x-height (- + = < > ~), low = just above baseline (_).
ink:   "gray" (default, threshold) for pencil/black; "color" for coloured markers.
Writes the woff2, an otf, and <out>.preview.png (all glyphs + the test line) to check.

Gotchas this handles (learned the hard way): potracer treats False as ink for boolean masks, so the
mask is inverted before tracing; touching letters need 'tight' or 'raw'; descender baselines must
come from the same row.
"""
import json, os, sys
import numpy as np, potrace
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen

spec = json.load(open(sys.argv[1]))
S_UNITS = 8.2      # font units per scan pixel: an ~85 px capital becomes ~700 units
SB = 6             # side bearing in px

def load_gray(path):
    return nd.gaussian_filter(np.asarray(Image.open(path).convert('L')).astype(float), 0.8)
def load_rgb(path):
    return nd.gaussian_filter(np.asarray(Image.open(path).convert('RGB')).astype(float), (0.8, 0.8, 0))
def crop_to_ink(m):
    ys, xs = np.where(m); return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ys.min(), xs.min()
def resize(m, fx, fy):
    im = Image.fromarray(m.astype(np.uint8) * 255).resize((max(1, round(m.shape[1] * fx)), max(1, round(m.shape[0] * fy))), Image.LANCZOS)
    return np.asarray(im) > 110

# ---- letters and digits from the alphabet sheet
A = load_gray(spec['sheet'])
ink = A < spec.get('threshold', 190); ink[:spec.get('skip_top', 0)] = False
lab, n = nd.label(nd.binary_dilation(ink, iterations=3)); cent = nd.center_of_mass(ink, lab, range(1, n + 1))
lab0, n0 = nd.label(ink); cent0 = nd.center_of_mass(ink, lab0, range(1, n0 + 1))
G = {}; order = []
for entry in spec['glyphs']:
    ch, (x0, y0, x1, y1) = entry[0], entry[1]; mode = entry[2] if len(entry) > 2 else 'groups'
    m = ink[y0:y1, x0:x1].copy()
    if mode != 'raw':
        ll, cc = (lab0, cent0) if mode == 'tight' else (lab, cent)
        xmax = entry[3] if len(entry) > 3 else x1 + 4
        sub = ll[y0:y1, x0:x1]
        for k in np.unique(sub[m]):
            cy, cx = cc[k - 1]
            if not (x0 - 4 <= cx <= xmax and y0 - 4 <= cy <= y1 + 4): m[sub == k] = False
    m = nd.binary_closing(m, iterations=1)
    l2, n2 = nd.label(m)
    if n2:
        sz = nd.sum(m, l2, range(1, n2 + 1)); m[np.isin(l2, np.where(sz < 12)[0] + 1)] = False
    bm, top, left = crop_to_ink(m)
    G[ch] = dict(bitmap=bm, top=y0 + top, bottom=y0 + top + bm.shape[0] - 1); order.append(ch)
for ch in order:
    if ch in spec.get('descenders', ''):
        G[ch]['base'] = G[order[order.index(ch) - 1]]['bottom']
    else:
        G[ch]['base'] = G[ch]['bottom']
glyphs = {ch: dict(bitmap=g['bitmap'], above=g['base'] - g['top']) for ch, g in G.items()}
capH = glyphs[spec.get('cap', 'H')]['above']; xh = glyphs[spec.get('xheight', 'x')]['above']

# ---- extra marks from any sheet
def place_above(place, h):
    return {'base': h, 'cap': capH, 'desc': int(h * 0.75), 'mid': xh // 2 + h // 2, 'low': h + 2}[place]
for ex in spec.get('extra', []):
    x0, y0, x1, y1 = ex['box']
    if ex.get('ink') == 'color':
        sub = load_rgb(ex['sheet'])[y0:y1, x0:x1]; m = (255 - sub.min(-1)) > ex.get('threshold', 55)
    else:
        m = load_gray(ex['sheet'])[y0:y1, x0:x1] < ex.get('threshold', 190)
    l2, n2 = nd.label(nd.binary_dilation(m, iterations=2)); sz = nd.sum(m, l2, range(1, n2 + 1))
    keep = (l2 == np.argmax(sz) + 1) if ex.get('largest') else np.isin(l2, np.where(sz > 0.03 * sz.max())[0] + 1)
    bm, _, _ = crop_to_ink(m & keep)
    if 'scale' in ex: bm = resize(bm, *ex['scale'])
    if ex.get('place', 'base') == 'base' and bm.shape[0] > capH * 1.05: bm = resize(bm, capH / bm.shape[0], capH / bm.shape[0])
    glyphs[ex['char']] = dict(bitmap=bm, above=place_above(ex.get('place', 'base'), bm.shape[0]))

# ---- punctuation derived from the letters themselves
dv = spec.get('derive', {})
if 'dot' in dv:
    l2, n2 = nd.label(G[dv['dot']]['bitmap'])
    k = min(range(1, n2 + 1), key=lambda k: np.where(l2 == k)[0].min())   # the topmost piece = the dot
    dot, _, _ = crop_to_ink(l2 == k); dot = nd.binary_dilation(dot, iterations=1); h, w = dot.shape
    glyphs.setdefault('.', dict(bitmap=dot, above=h))
    glyphs.setdefault('·', dict(bitmap=dot, above=xh // 2 + h // 2))
    col = np.zeros((xh, w), bool); col[:h] = dot; col[-h:] |= dot; glyphs.setdefault(':', dict(bitmap=col, above=xh))
    ell = np.zeros((h, w * 3 + 16), bool)
    for i in range(3): ell[:, i * (w + 8): i * (w + 8) + w] = dot
    glyphs.setdefault('…', dict(bitmap=ell, above=h))
    if 'stick' in dv:
        st = G[dv['stick']]['bitmap']; sh = G[dv['stick']]['base'] - G[dv['stick']]['top']
        ex = np.zeros((sh + 4, max(w, st.shape[1])), bool); lb = resize(st, 1, (sh - h - 10) / st.shape[0])
        ex[:lb.shape[0], :lb.shape[1]] = lb; ex[-h:, :w] |= dot; glyphs.setdefault('!', dict(bitmap=ex, above=sh + 4))
if 'stick' in dv:
    st = G[dv['stick']]['bitmap']; ap_ = st[:max(8, st.shape[0] // 3)]
    glyphs.setdefault("'", dict(bitmap=ap_, above=capH)); glyphs.setdefault(',', dict(bitmap=ap_[:max(6, ap_.shape[0] * 2 // 3)], above=6))
if 'paren' in dv:
    p = resize(G[dv['paren']]['bitmap'], 0.42, 1.25)
    glyphs.setdefault('(', dict(bitmap=p, above=p.shape[0] - 18)); glyphs.setdefault(')', dict(bitmap=p[:, ::-1], above=p.shape[0] - 18))
if '-' in glyphs:
    d = glyphs['-']['bitmap']
    glyphs.setdefault('–', dict(bitmap=resize(d, 1.6, 1), above=glyphs['-']['above']))
    glyphs.setdefault('_', dict(bitmap=resize(d, 1.9, 1), above=d.shape[0] + 2))
    if '+' not in glyphs:
        pl = np.zeros((d.shape[1], d.shape[1]), bool); r0 = (pl.shape[0] - d.shape[0]) // 2
        pl[r0:r0 + d.shape[0]] |= d; pl |= pl.T; glyphs['+'] = dict(bitmap=pl, above=xh // 2 + pl.shape[0] // 2)

# ---- trace and assemble
def trace(bm, above):
    bm = nd.binary_dilation(bm, iterations=spec.get('weight', 1)) if spec.get('weight', 1) else bm
    pad = np.pad(bm, 2)
    path = potrace.Bitmap(~pad).trace(turdsize=3, alphamax=1.0, opticurve=True, opttolerance=0.3)   # ~ : see docstring
    top = above + 2
    tx = lambda p: (round((p.x - 2 + SB) * S_UNITS), round((top - p.y) * S_UNITS))
    return path, tx, bm.shape[1]
chars = sorted(glyphs)
gname = lambda c: f'uni{ord(c):04X}'
fb = FontBuilder(1000, isTTF=False)
fb.setupGlyphOrder(['.notdef', 'space'] + [gname(c) for c in chars])
fb.setupCharacterMap({32: 'space', 160: 'space', **{ord(c): gname(c) for c in chars}})
cs, metrics = {}, {}
p = T2CharStringPen(300, None); cs['.notdef'] = p.getCharString(); metrics['.notdef'] = (300, 0)
sp = int(26 * S_UNITS); p = T2CharStringPen(sp, None); cs['space'] = p.getCharString(); metrics['space'] = (sp, 0)
for c in chars:
    path, tx, w = trace(glyphs[c]['bitmap'], glyphs[c]['above'])
    adv = round((w + 2 * SB) * S_UNITS); pen = T2CharStringPen(adv, None)
    for curve in path:
        pen.moveTo(tx(curve.start_point))
        for seg in curve.segments:
            if seg.is_corner: pen.lineTo(tx(seg.c)); pen.lineTo(tx(seg.end_point))
            else: pen.curveTo(tx(seg.c1), tx(seg.c2), tx(seg.end_point))
        pen.closePath()
    cs[gname(c)] = pen.getCharString(); metrics[gname(c)] = (adv, round(SB * S_UNITS))
ps = spec['family'].replace(' ', '') + '-Regular'
fb.setupCFF(ps, {'FullName': spec['family']}, cs, {})
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=930, descent=-430)
fb.setupNameTable({'familyName': spec['family'], 'styleName': 'Regular'})
fb.setupOS2(sTypoAscender=930, sTypoDescender=-430, usWinAscent=1000, usWinDescent=480, sxHeight=round(xh * S_UNITS), sCapHeight=round(capH * S_UNITS))
fb.setupPost()
out = spec['out']; os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
otf = os.path.splitext(out)[0] + '.otf'
fb.save(otf)
fb.font.flavor = 'woff2'; fb.save(out)
print(f'{len(chars)} glyphs: {"".join(chars)}')
print(f'{out} ({os.path.getsize(out)} bytes), {otf}')
# preview
f = ImageFont.truetype(otf, 44); f2 = ImageFont.truetype(otf, 24)
im = Image.new('RGB', (1400, 230), (250, 247, 239)); d = ImageDraw.Draw(im)
d.text((20, 10), spec.get('test', 'The quick brown fox jumps over 120 lazy dogs! ~20s 70%'), font=f, fill=(36, 33, 30))
d.text((20, 90), ''.join(c for c in chars if c.isalpha()), font=f2, fill=(36, 33, 30))
d.text((20, 140), ''.join(c for c in chars if not c.isalpha()), font=f2, fill=(36, 33, 30))
im.save(out + '.preview.png'); print('preview:', out + '.preview.png')
