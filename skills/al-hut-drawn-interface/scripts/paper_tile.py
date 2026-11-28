#!/usr/bin/env python3
"""Make a seamless paper texture tile from the blank paper on Al Hut's scans.

    python paper_tile.py OUT.webp SHEET [SHEET ...] [--gain 4] [--tone 250,247,239]

His scanner pushes paper to pure white, which kills the grain in most places. This searches every
sheet for the blank patch that kept the most real grain (no ink, not clipped), lifts that grain
(remove shading, amplify the fine detail around a warm paper tone), and mirrors it into a tile
that repeats without seams. Use the same tile for page AND panels, so panels never show a
separate lighter sheet.
"""
import argparse
import numpy as np
from PIL import Image
from scipy import ndimage as nd
ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('sheets', nargs='+')
ap.add_argument('--gain', type=float, default=4.0); ap.add_argument('--tone', default='250,247,239')
ap.add_argument('--size', type=int, default=180)
a = ap.parse_args(); S = a.size; best = None
for f in a.sheets:
    A = np.asarray(Image.open(f).convert('RGB')).astype(float); H, W, _ = A.shape
    for y in range(40, H - S - 40, 30):
        for x in range(20, W - S - 20, 30):
            p = A[y:y + S, x:x + S]
            if p.min() < 200: continue                       # ink in it
            score = (p[..., 2] < 251.5).mean()               # share of pixels not clipped to white
            if best is None or score > best[0]: best = (score, f, x, y)
if not best: raise SystemExit('no blank patch found; try --size 120')
score, f, x, y = best
print(f'best patch: {f} at {x},{y} ({score:.0%} unclipped)')
p = np.asarray(Image.open(f).convert('RGB').crop((x, y, x + S, y + S))).astype(float)
grain = nd.gaussian_filter(p - nd.gaussian_filter(p, (24, 24, 0)), (0.6, 0.6, 0))
t = np.clip(np.array([float(v) for v in a.tone.split(',')]) + grain * a.gain, 0, 255)
tile = np.concatenate([t, t[:, ::-1]], 1); tile = np.concatenate([tile, tile[::-1]], 0)
Image.fromarray(tile.astype(np.uint8)).save(a.out, 'WEBP', quality=82, method=6)
print(f'{a.out}: {tile.shape[1]}x{tile.shape[0]}')
