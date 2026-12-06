"""Background removal.

Prefers `rembg` (real AI segmentation) when installed. Falls back to a
Pillow solid-background remover that makes near-uniform background pixels
transparent — good for white studio backdrops, not for busy photos.
The fallback is honest about that in the README and in its return value.
"""
from __future__ import annotations

import io

from PIL import Image


def remove_background(raw: bytes) -> tuple[bytes, str]:
    """Return (png_bytes, method) where method is 'rembg' or 'pillow-fallback'."""
    try:
        from rembg import remove  # type: ignore
        out = remove(raw)
        return out, "rembg"
    except Exception:
        pass
    img = Image.open(io.BytesIO(raw)).convert("RGBA")
    # Sample the corner pixels as the background colour.
    w, h = img.size
    corners = [img.getpixel(p) for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]]
    br = sum(c[0] for c in corners) // 4
    bg = sum(c[1] for c in corners) // 4
    bb = sum(c[2] for c in corners) // 4
    px = img.load()
    for yy in range(h):
        for xx in range(w):
            r, g, b, a = px[xx, yy]
            dist = abs(r - br) + abs(g - bg) + abs(b - bb)
            if dist < 90:
                px[xx, yy] = (r, g, b, 0)
            elif dist < 160:
                px[xx, yy] = (r, g, b, int(255 * (dist - 90) / 70))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue(), "pillow-fallback"
