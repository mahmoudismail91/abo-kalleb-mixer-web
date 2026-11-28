#!/usr/bin/env python3
"""Turn a cut-out hand-drawn box into a frame image that stretches cleanly (CSS border-image, Max).

    python straighten_frame.py BOX.png OUT.webp

A drawn box is never square: its edges tilt. Stretched as-is, the tilted parts smear into thick
bands. This removes only the tilt of each edge (a straight-line fit per edge), keeping every wobble,
and keeps just the drawn line (nothing inside it: panels show the page's own paper, see
references/web-patterns.md). Prints the size and border-image slice values to use.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
PAD = 6

def warp(img, ink, axis):
    if axis == 1: img = img.transpose(1, 0, 2); ink = ink.T
    H, W = ink.shape; cols = np.arange(W)
    top = np.full(W, np.nan); bot = np.full(W, np.nan)
    for x in cols:
        ys = np.where(ink[:, x])[0]
        if len(ys) > 1 and ys[-1] - ys[0] > H * 0.4: top[x], bot[x] = ys[0], ys[-1]
    ok = ~np.isnan(top) & (cols > W * 0.08) & (cols < W * 0.92)
    T = np.polyval(np.polyfit(cols[ok], top[ok], 1), cols); B = np.polyval(np.polyfit(cols[ok], bot[ok], 1), cols)
    newH = int(round(np.median(B[ok] - T[ok]))) + 2 * PAD
    out = np.zeros((newH, W, img.shape[2])); v = np.arange(newH)
    for x in cols:
        sy = T[x] + (v - PAD) / (newH - 2 * PAD) * (B[x] - T[x])
        for c in range(img.shape[2]): out[:, x, c] = nd.map_coordinates(img[:, x, c], [sy], order=1)
    return out.transpose(1, 0, 2) if axis == 1 else out

im = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float)
a = im[..., 3:4] / 255
pm = np.concatenate([im[..., :3] * a, a * 255], -1)          # premultiplied: no light fringes
pm = warp(pm, im[..., 3] > 90, 0)
pm = warp(pm, pm[..., 3] > 90, 1)
a = pm[..., 3:4] / 255
rgb = np.where(a > 0.004, pm[..., :3] / np.maximum(a, 1e-3), 0)
outimg = Image.fromarray(np.clip(np.concatenate([rgb, a * 255], -1), 0, 255).astype(np.uint8), 'RGBA')
outimg.save(sys.argv[2], 'WEBP', quality=88, method=6) if sys.argv[2].endswith('.webp') else outimg.save(sys.argv[2])
# slice values: how far in from each side the drawn line reaches (+ a little margin)
m = np.asarray(outimg)[..., 3] > 60; H, W = m.shape
mid_c = slice(int(W * 0.2), int(W * 0.8)); mid_r = slice(int(H * 0.25), int(H * 0.75))
def reach(arr):   # deepest ink row within the first 45% of each line
    lim = int(arr.shape[0] * 0.45); d = 0
    for col in arr.T:
        ys = np.where(col[:lim])[0]
        if len(ys): d = max(d, ys.max())
    return d + 4
t = reach(m[:, mid_c]); b = reach(m[::-1, mid_c]); l = reach(m[mid_r, :].T); r = reach(m[mid_r, ::-1].T)
print(f'{sys.argv[2]}: {W}x{H}')
print(f'border-image: url(...) {t} {r} {b} {l} / {round(t*.58)}px {round(r*.58)}px {round(b*.58)}px {round(l*.58)}px stretch;')
print('(widths ≈ 0.58 × slices; scale them together to make the line thinner or bolder)')
