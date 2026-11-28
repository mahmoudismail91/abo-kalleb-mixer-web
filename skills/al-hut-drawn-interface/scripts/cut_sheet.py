#!/usr/bin/env python3
"""Cut drawings off a scanned sheet: paper removed, ink colour and texture kept.

    python cut_sheet.py SPEC.json

SPEC.json:
{
  "sheet": "scans/sheet6.jpg",
  "out": "ui/s6",                 # folder for the images (created)
  "format": "webp",               # webp (default) or png (png for cursors / Max)
  "contact": "contact_s6.png",    # optional: one sheet showing every cut on paper colour, to check
  "items": [
    {"name": "pace", "box": [130, 1383, 522, 1566], "height": 90},
    {"name": "reverb", "box": [103, 168, 447, 268], "keep": "teal"},
    {"name": "sync", "box": [188, 1468, 524, 1662], "keep": "black", "erase": [[370, 1460, 530, 1494]]},
    {"name": "box", "box": [48, 1648, 562, 1797], "keep": "grey", "largest": true},
    {"name": "d3", "box": [404, 1086, 497, 1203], "keep": "green", "scale": 0.6}
  ]
}

Item options (all optional except name and box, which is [x0, y0, x1, y1] in scan pixels):
  keep      ink class to keep (inklib.classes: black dark grey teal green blue magenta pink gold
            orange purple). Use it whenever another colour crosses or touches the drawing.
  drop      ink class to remove (e.g. "pink" when a pink line runs through black strokes).
  bridge    ink class whose crossings to patch: where that colour cuts through the kept strokes
            (kept ink within ~5 px on two opposite sides), fill with the strokes' own dark ink.
            Use with drop, e.g. {"keep": "dark", "drop": "pink", "bridge": "pink"}.
  largest   true: keep only the biggest connected piece (frames, single blobs, cursors).
  min_frac  drop pieces smaller than this fraction of the biggest (default: only specks < 20 px).
  tight     true: a piece belongs here only if its centre is inside the box. Fixes neighbours
            that reach into the box (T bar over the t, the stem of p inside the P's box).
  edge_clean true: drop small pieces cut off at the box edge (they belong to the neighbour).
  erase     list of [x0, y0, x1, y1] scan rectangles to wipe first.
  height / scale   output size: max height in px, or a scale factor. Default: full scan size.
  boost     multiply alpha (faint crayon smudges: 3-5).
Prints name and output size for every item and writes OUT/sizes.json.
"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import inklib

spec = json.load(open(sys.argv[1]))
A = np.asarray(Image.open(spec['sheet']).convert('RGB')).astype(float)
paper = np.array(spec['paper'], float) if 'paper' in spec else inklib.paper_color(A)
alpha, ink = inklib.color_to_alpha(A, paper)
C = inklib.classes(A)
out = spec['out']; os.makedirs(out, exist_ok=True)
fmt = spec.get('format', 'webp')
sizes = {}
lab_all, _ = nd.label(alpha > 0.15)                       # strokes, for 'tight'

def bridge_gaps(it, x0, y0, x1, y1):
    # where another colour crosses a stroke: kept ink close by on two opposite sides
    P = 8
    ya, yb, xa, xb = max(0, y0 - P), min(A.shape[0], y1 + P), max(0, x0 - P), min(A.shape[1], x1 + P)
    keep = C[it.get('keep', 'dark')][ya:yb, xa:xb] & (alpha[ya:yb, xa:xb] > 0.12)
    cross = C[it['bridge']][ya:yb, xa:xb] & (alpha[ya:yb, xa:xb] > 0.05)
    k = nd.binary_dilation(keep, iterations=1)
    near = lambda dy, dx: np.roll(np.roll(k, dy, 0), dx, 1)
    fill = cross & ((near(5, 0) & near(-5, 0)) | (near(0, 5) & near(0, -5)))
    fill = nd.binary_dilation(fill, iterations=1) & cross
    return fill[y0 - ya:y0 - ya + (y1 - y0), x0 - xa:x0 - xa + (x1 - x0)]
for it in spec['items']:
    x0, y0, x1, y1 = it['box']
    a = alpha[y0:y1, x0:x1].copy()
    mask = np.ones_like(a, bool)
    if it.get('keep'): mask &= nd.binary_dilation(C[it['keep']][y0:y1, x0:x1] & (a > 0.08), iterations=2)
    if it.get('drop'): mask &= ~nd.binary_dilation(C[it['drop']][y0:y1, x0:x1], iterations=2)
    for ex0, ey0, ex1, ey1 in it.get('erase', []):
        mask[max(0, ey0 - y0):max(0, ey1 - y0), max(0, ex0 - x0):max(0, ex1 - x0)] = False
    a *= mask
    if it.get('bridge'):
        f = bridge_gaps(it, x0, y0, x1, y1)
        body = (a > 0.4) & ~f                                  # the stroke's own colour and strength
        if body.any():
            col = np.median(ink[y0:y1, x0:x1][body], axis=0); lev = float(np.median(a[body]))
            a = np.where(f, lev, a)
            patch = ink[y0:y1, x0:x1].copy(); patch[f] = col; ink[y0:y1, x0:x1] = patch
    if it.get('tight'):
        ll = lab_all[y0:y1, x0:x1]
        for k in np.unique(ll[ll > 0]):
            ys, xs = np.where(lab_all == k)
            if not (x0 <= xs.mean() <= x1 and y0 <= ys.mean() <= y1): a[ll == k] = 0
    lab, n = nd.label(nd.binary_dilation(a > 0.12, iterations=2))
    if n:
        sz = nd.sum(a, lab, range(1, n + 1)); big = sz.max()
        drop = set(np.where(sz < 20)[0] + 1)
        if it.get('largest'): drop |= set(i + 1 for i in range(n) if sz[i] < big)
        if it.get('min_frac'): drop |= set(np.where(sz < it['min_frac'] * big)[0] + 1)
        if it.get('edge_clean'):
            H, W = a.shape
            for i, sl in enumerate(nd.find_objects(lab)):
                touches = sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == H or sl[1].stop == W
                if touches and sz[i] < 0.05 * big: drop.add(i + 1)
        if drop: a[np.isin(lab, list(drop))] = 0
    a = np.minimum(1, a * it.get('boost', 1))
    im = Image.fromarray(np.dstack([ink[y0:y1, x0:x1], a * 255]).astype(np.uint8), 'RGBA')
    bb = im.getbbox()
    if not bb:
        print(f"{it['name']}: EMPTY (box or colour filter wrong)"); continue
    im = im.crop(bb)
    if it.get('scale'): im = im.resize((max(1, round(im.width * it['scale'])), max(1, round(im.height * it['scale']))), Image.LANCZOS)
    elif it.get('height') and im.height > it['height']:
        im = im.resize((max(1, round(im.width * it['height'] / im.height)), it['height']), Image.LANCZOS)
    path = os.path.join(out, f"{it['name']}.{fmt}")
    if fmt == 'webp': im.save(path, 'WEBP', quality=86, method=6)
    else: im.save(path, optimize=True)
    sizes[it['name']] = [im.width, im.height]
    print(f"{it['name']}: {im.width}x{im.height}  (ink top-left in scan: {x0 + bb[0]},{y0 + bb[1]})")
json.dump(sizes, open(os.path.join(out, 'sizes.json'), 'w'), indent=0)
if spec.get('contact'):
    W = 1500; sheet = Image.new('RGBA', (W, 3000), tuple(int(v) for v in paper) + (255,)); x = y = 10; rh = 0
    from PIL import ImageDraw
    d = ImageDraw.Draw(sheet)
    for name in sizes:
        im = Image.open(os.path.join(out, f'{name}.{fmt}')).convert('RGBA')
        k = min(1, 300 / im.width, 160 / im.height); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))))
        if x + im.width > W - 10: x = 10; y += rh + 26; rh = 0
        d.text((x, y), name, fill=(200, 0, 0)); sheet.alpha_composite(im, (x, y + 13))
        x += im.width + 18; rh = max(rh, im.height + 13)
    sheet.crop((0, 0, W, y + rh + 12)).save(spec['contact'])
    print('contact sheet:', spec['contact'])
