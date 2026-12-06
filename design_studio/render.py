"""Render a design dict to a Pillow image (PNG/JPG/PDF export)."""
from __future__ import annotations

import base64
import io
import os
import re

from PIL import Image, ImageDraw, ImageFont

from .models import validate_design

_FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts",
    "/usr/local/share/fonts",
]


def _find_font(font: str, bold: bool) -> str | None:
    names = []
    if font == "serif":
        names = ["DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"]
    elif font == "mono":
        names = ["DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"]
    else:
        names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None


def _load_font(font: str, bold: bool, size: int) -> ImageFont.FreeTypeFont:
    path = _find_font(font, bold)
    if path:
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            pass
    return ImageFont.load_default()


def _hex_to_rgb(hexstr: str) -> tuple[int, int, int]:
    h = hexstr.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return (17, 17, 17)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_w: float) -> list[str]:
    lines: list[str] = []
    for para in str(text).split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _decode_image(data: str) -> Image.Image | None:
    try:
        if "," in data:
            data = data.split(",", 1)[1]
        raw = base64.b64decode(data)
        return Image.open(io.BytesIO(raw)).convert("RGBA")
    except Exception:
        return None


def render_design(design: dict) -> Image.Image:
    """Render a validated design to an RGB Pillow image."""
    d = validate_design(design)
    canvas = Image.new("RGBA", (d["width"], d["height"]),
                       _hex_to_rgb(d["background"]) + (255,))
    for el in d["elements"]:
        layer = Image.new("RGBA", (d["width"], d["height"]), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        x, y, w, h = el["x"], el["y"], el["w"], el["h"]
        t = el["type"]
        if t == "rect":
            draw.rectangle([x, y, x + w, y + h], fill=_hex_to_rgb(el.get("fill", "#3B82F6")) + (255,))
            if el.get("outline"):
                draw.rectangle([x, y, x + w, y + h], outline=_hex_to_rgb(el["outline"]) + (255,), width=3)
        elif t == "ellipse":
            draw.ellipse([x, y, x + w, y + h], fill=_hex_to_rgb(el.get("fill", "#3B82F6")) + (255,))
        elif t == "line":
            draw.line([x, y + h / 2, x + w, y + h / 2],
                      fill=_hex_to_rgb(el.get("color", "#111111")) + (255,),
                      width=int(el.get("thickness", 4)))
        elif t == "text":
            font = _load_font(el.get("font", "sans"), el.get("bold", False), el["font_size"])
            lines = _wrap(draw, el.get("text", ""), font, w)
            lh = int(el["font_size"] * 1.25)
            cy = y
            for i, line in enumerate(lines):
                ly = cy + i * lh
                if el.get("align") == "center":
                    tw = draw.textlength(line, font=font)
                    lx = x + (w - tw) / 2
                elif el.get("align") == "right":
                    tw = draw.textlength(line, font=font)
                    lx = x + w - tw
                else:
                    lx = x
                draw.text((lx, ly), line, font=font,
                          fill=_hex_to_rgb(el.get("color", "#111111")) + (255,))
        elif t == "image":
            img = _decode_image(el.get("data", ""))
            if img is not None:
                img = img.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
                layer.paste(img, (int(x), int(y)), img)
                canvas.alpha_composite(layer)
                continue
        # rotation (rect / ellipse / text / line only)
        rot = el.get("rotation", 0) or 0
        if rot:
            layer = layer.rotate(-rot, resample=Image.BICUBIC, center=(x + w / 2, y + h / 2))
        canvas.alpha_composite(layer)
    return canvas.convert("RGB")


def export_bytes(design: dict, fmt: str = "png") -> bytes:
    fmt = fmt.lower()
    if fmt not in ("png", "jpg", "pdf"):
        raise ValueError("format must be png, jpg or pdf")
    img = render_design(design)
    buf = io.BytesIO()
    if fmt == "png":
        img.save(buf, "PNG")
    elif fmt == "jpg":
        img.save(buf, "JPEG", quality=92)
    else:
        img.save(buf, "PDF", resolution=150.0)
    return buf.getvalue()
