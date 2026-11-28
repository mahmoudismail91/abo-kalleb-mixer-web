#!/usr/bin/env python3
"""Make a mouse cursor from a cut-out drawing.

    python make_cursor.py DRAWING.png OUT.png [--size 32] [--hotspot top|center|X,Y]

Browsers want cursors at most 32x32 for normal use (128 max). PNG works everywhere (webp does not
in every browser). 'top' puts the click point on the drawing's topmost ink (arrow tip, finger tip);
'center' for hands that grab and for waiting cursors. Prints the CSS value to use.
"""
import argparse
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--size', type=int, default=32); ap.add_argument('--hotspot', default='top')
a = ap.parse_args(); S = 32
im = Image.open(a.src).convert('RGBA'); im = im.crop(im.getbbox())
k = min(a.size, S - 2) / max(im.size); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
c = Image.new('RGBA', (S, S)); oy = (S - im.height) // 2 if a.hotspot == 'center' else 1
c.alpha_composite(im, ((S - im.width) // 2, oy)); c.save(a.out, optimize=True)
al = np.asarray(c)[..., 3]
if a.hotspot == 'top':
    ys, xs = np.where(al > 120); t = ys.min(); hx, hy = int(round(xs[ys <= t + 1].mean())), int(t)
elif a.hotspot == 'center': hx, hy = S // 2, S // 2
else: hx, hy = (int(v) for v in a.hotspot.split(','))
print(f"cursor: url('{a.out}') {hx} {hy}, auto;")
