"""Data model for Free Design Studio.

A design is a canvas (width x height, background colour) plus a list of
elements. Elements are plain dicts so they round-trip through JSON, the
SQLite store and the browser editor unchanged.
"""
from __future__ import annotations

import copy
import uuid

ELEMENT_TYPES = {"text", "rect", "ellipse", "line", "image"}
FONTS = ["sans", "serif", "mono"]
PRESETS = {
    "1080x1080": (1080, 1080),
    "1080x1350": (1080, 1350),
    "1920x1080": (1920, 1080),
    "1200x628": (1200, 628),
    "A4": (794, 1123),
    "800x800": (800, 800),
}


def new_id() -> str:
    return uuid.uuid4().hex[:12]


def validate_element(el: dict) -> dict:
    """Validate one element, filling defaults. Raises ValueError on bad input."""
    if not isinstance(el, dict):
        raise ValueError("element must be an object")
    etype = el.get("type")
    if etype not in ELEMENT_TYPES:
        raise ValueError(f"unknown element type: {etype!r}")
    out = {
        "id": str(el.get("id") or new_id()),
        "type": etype,
        "x": float(el.get("x", 0)),
        "y": float(el.get("y", 0)),
        "w": float(el.get("w", 200)),
        "h": float(el.get("h", 100)),
        "rotation": float(el.get("rotation", 0) or 0),
    }
    if out["w"] <= 0 or out["h"] <= 0:
        raise ValueError("element width/height must be positive")
    if etype == "text":
        out.update({
            "text": str(el.get("text", "Text")),
            "font_size": int(el.get("font_size", 48)),
            "font": str(el.get("font", "sans")),
            "bold": bool(el.get("bold", False)),
            "color": str(el.get("color", "#111111")),
            "align": str(el.get("align", "left")),
        })
        if out["font"] not in FONTS:
            raise ValueError(f"unknown font: {out['font']!r}")
        if not 6 <= out["font_size"] <= 400:
            raise ValueError("font_size must be 6..400")
    elif etype in ("rect", "ellipse"):
        out.update({
            "fill": str(el.get("fill", "#3B82F6")),
            "outline": str(el.get("outline", "")),
        })
    elif etype == "line":
        out.update({
            "color": str(el.get("color", "#111111")),
            "thickness": int(el.get("thickness", 4)),
        })
    elif etype == "image":
        data = el.get("data", "")
        if not isinstance(data, str) or not data:
            raise ValueError("image element needs 'data' (data URL)")
        out["data"] = data
    return out


def validate_design(d: dict) -> dict:
    """Validate a whole design, filling defaults. Raises ValueError."""
    if not isinstance(d, dict):
        raise ValueError("design must be an object")
    w = int(d.get("width", 1080))
    h = int(d.get("height", 1080))
    if not (100 <= w <= 4000 and 100 <= h <= 4000):
        raise ValueError("design size must be 100..4000 px per side")
    elements = [validate_element(e) for e in d.get("elements", [])]
    return {
        "id": str(d.get("id") or new_id()),
        "name": str(d.get("name", "Untitled design")),
        "width": w,
        "height": h,
        "background": str(d.get("background", "#FFFFFF")),
        "elements": elements,
    }


def blank_design(width: int = 1080, height: int = 1080, name: str = "Untitled design") -> dict:
    return validate_design({"width": width, "height": height, "name": name, "elements": []})


def resize_design(design: dict, width: int, height: int) -> dict:
    """Resize a design, scaling every element proportionally."""
    d = copy.deepcopy(validate_design(design))
    sx, sy = width / d["width"], height / d["height"]
    for el in d["elements"]:
        el["x"] *= sx
        el["y"] *= sy
        el["w"] *= sx
        el["h"] *= sy
        if el["type"] == "text":
            el["font_size"] = max(6, int(el["font_size"] * min(sx, sy)))
    d["width"], d["height"] = width, height
    return d
