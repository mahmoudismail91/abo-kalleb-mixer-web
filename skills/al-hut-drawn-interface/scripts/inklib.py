"""Shared helpers: paper colour, colour-to-alpha, ink colour classes.

Colour-to-alpha (like GIMP's): alpha = how far a pixel is from the paper; the ink colour is
"unmixed" from the paper, so marker, pencil and paint keep their real colour and texture and
sit naturally on any background.
"""
import numpy as np

def paper_color(A):
    """The scan's paper: median of the brightest third of pixels (robust to lots of ink)."""
    lum = A.mean(-1)
    bright = A[lum >= np.percentile(lum, 66)]
    return np.median(bright.reshape(-1, 3), axis=0)

def color_to_alpha(A, paper, floor=0.07, gain=1.25):
    alpha = np.clip(((paper - A) / np.maximum(paper, 1)).max(-1), 0, 1)
    alpha = np.clip((alpha - floor) / (1 - floor), 0, 1)        # drops paper grain and scanner noise
    alpha = np.minimum(1, alpha * gain)                          # a bit more body for thin pencil
    ink = np.clip(paper - (paper - A) / np.maximum(alpha[..., None], 1e-3), 0, 255)
    return alpha, ink

def classes(A):
    """Masks for the ink colours Al Hut uses. Combine with ~ or | as needed."""
    r, g, b = A[..., 0], A[..., 1], A[..., 2]
    mx, mn = A.max(-1), A.min(-1); sat = mx - mn
    pinkish = (r > g + 40) & (b > g + 20)
    return {
        'black': (mx < 110) & (sat < 45),       # brush, black marker
        'dark': (sat < 50),                     # black + grey pencil + grey marker
        'grey': (sat < 45),
        'teal': (g > r + 40) & (b > r + 30),
        'green': (g > r + 25) & (g > b + 5),
        'blue': (b > r + 30) & (b > g + 20),     # blue/violet marker
        'magenta': (r > g + 50) & (b > g + 10) & (r < 200),
        'pink': pinkish | ((r > g + 40) & (r > b + 10)),
        'gold': (r > b + 35) & (g > b + 12) & (r < 245) & ~pinkish,
        'orange': (r > g + 40) & (g > b + 20),
        'purple': (b > g + 15) & (r > g) & (r < b + 30),
        'any': np.ones(A.shape[:2], bool),
    }
