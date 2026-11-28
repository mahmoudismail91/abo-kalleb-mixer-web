#!/usr/bin/env python3
"""Find the separate drawings on a scanned sheet and write a labelled overview.

    python find_elements.py SHEET OUT_overview.png [--color gold] [--dilate 7] [--min 150] [--scale 0.5]

Prints one line per drawing:  index  x0 y0 x1 y1  ink-pixels   (full-resolution coordinates)
--color limits detection to one ink class (see inklib.CLASSES), useful when a drawing in one
colour crosses another (a pink line over black strokes, magenta dots among gold blobs).
Boxes from dilation include ~dilate px of margin. Overlapping boxes mean touching drawings:
separate them later with cut_sheet.py options (keep colour, tight, largest, erase).
"""
import argparse
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import inklib

ap = argparse.ArgumentParser()
ap.add_argument('sheet'); ap.add_argument('out')
ap.add_argument('--color'); ap.add_argument('--dilate', type=int, default=7)
ap.add_argument('--min', type=int, default=150); ap.add_argument('--scale', type=float, default=0.5)
ap.add_argument('--skip-top', type=int, default=0, help='ignore the top N px (scanner lid edge)')
a = ap.parse_args()
im = Image.open(a.sheet).convert('RGB'); A = np.asarray(im).astype(float)
paper = inklib.paper_color(A)
ink = (paper - A).max(-1) > 55
if a.color: ink &= inklib.classes(A)[a.color]
ink[:a.skip_top] = False
ink[-12:] = False   # scanner edge at the bottom
lab, n = nd.label(nd.binary_dilation(ink, iterations=a.dilate))
res = []
for i, sl in enumerate(nd.find_objects(lab)):
    m = (lab[sl] == i + 1) & ink[sl]
    if m.sum() < a.min: continue
    res.append((sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, int(m.sum())))
res.sort(key=lambda r: (r[1] // 60, r[0]))
out = im.copy(); d = ImageDraw.Draw(out)
for k, (x0, y0, x1, y1, area) in enumerate(res):
    print(k, x0, y0, x1, y1, area)
    d.rectangle([x0, y0, x1, y1], outline=(0, 120, 255), width=3)
    d.text((x0 + 4, y0 + 3), str(k), fill=(255, 0, 0))
out.resize((round(im.width * a.scale), round(im.height * a.scale))).save(a.out)
print(f'paper colour {paper.round().tolist()}; {len(res)} drawings; overview {a.out}')
