#!/usr/bin/env python3
"""Render part of a scan with a labelled coordinate grid, to read exact pixel boxes.

    python grid.py SHEET X0 Y0 X1 Y1 OUT.png [--step 50]

Red lines every 100 px, blue every 50 (or --step). Each label sits just BELOW / RIGHT of
its own line, so read a coordinate from the line above or left of the label.
Keep regions under ~900 px wide so the image is shown 1:1 and coordinates stay exact.
"""
import argparse
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('sheet'); ap.add_argument('x0', type=int); ap.add_argument('y0', type=int)
ap.add_argument('x1', type=int); ap.add_argument('y1', type=int); ap.add_argument('out')
ap.add_argument('--step', type=int, default=50)
a = ap.parse_args()
im = Image.open(a.sheet).convert('RGB')
c = im.crop((a.x0, a.y0, a.x1, a.y1)); d = ImageDraw.Draw(c)
for x in range((a.x0 // a.step + 1) * a.step, a.x1, a.step):
    d.line([(x - a.x0, 0), (x - a.x0, a.y1 - a.y0)], fill=(255, 0, 0) if x % 100 == 0 else (0, 200, 255))
    d.text((x - a.x0 + 2, 2), str(x), fill=(255, 0, 0))
for y in range((a.y0 // a.step + 1) * a.step, a.y1, a.step):
    d.line([(0, y - a.y0), (a.x1 - a.x0, y - a.y0)], fill=(255, 0, 0) if y % 100 == 0 else (0, 200, 255))
    d.text((2, y - a.y0 + 2), str(y), fill=(255, 0, 0))
c.save(a.out)
print(f'{a.out}: {c.width}x{c.height}')
