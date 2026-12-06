"""Tests for Free Design Studio — rendering, templates, store, API."""
import base64
import io
import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from design_studio.bgremove import remove_background
from design_studio.history import History
from design_studio.models import blank_design, resize_design, validate_design, validate_element
from design_studio.render import export_bytes, render_design
from design_studio.store import DesignStore
from design_studio.templates import get_template, list_templates


def sample_design():
    return validate_design({
        "name": "Test", "width": 400, "height": 300, "background": "#FFFFFF",
        "elements": [
            {"type": "text", "x": 20, "y": 20, "w": 360, "h": 60, "text": "Hello World", "font_size": 40, "color": "#111111", "bold": True},
            {"type": "rect", "x": 20, "y": 100, "w": 100, "h": 80, "fill": "#3B82F6"},
            {"type": "ellipse", "x": 150, "y": 100, "w": 100, "h": 80, "fill": "#F59E0B"},
            {"type": "line", "x": 20, "y": 220, "w": 360, "h": 6, "color": "#111111", "thickness": 4},
        ],
    })


def test_validate_rejects_bad_type():
    with pytest.raises(ValueError):
        validate_element({"type": "sparkle", "x": 0, "y": 0, "w": 10, "h": 10})


def test_validate_rejects_bad_size():
    with pytest.raises(ValueError):
        validate_design({"width": 10, "height": 10})


def test_blank_design_defaults():
    d = blank_design()
    assert d["width"] == 1080 and d["height"] == 1080 and d["elements"] == []


def test_templates_list_and_load():
    tpl = list_templates()
    assert len(tpl) == 8
    kinds = {t["kind"] for t in tpl}
    assert {"Social post", "Poster", "Presentation", "Resume"} <= kinds
    d = get_template("social-bold")
    assert d["width"] == 1080 and len(d["elements"]) >= 4
    with pytest.raises(KeyError):
        get_template("nope")


def test_render_size_and_pixels():
    img = render_design(sample_design())
    assert img.size == (400, 300)
    # rectangle area should be blue-ish
    assert img.getpixel((70, 140))[2] > 150
    # ellipse area should be amber-ish
    assert img.getpixel((200, 140))[0] > 200


def test_export_png_jpg_pdf():
    d = sample_design()
    png = export_bytes(d, "png")
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    jpg = export_bytes(d, "jpg")
    assert jpg[:2] == b"\xff\xd8"
    pdf = export_bytes(d, "pdf")
    assert pdf[:4] == b"%PDF"
    with pytest.raises(ValueError):
        export_bytes(d, "gif")


def test_resize_scales_elements():
    d = resize_design(sample_design(), 800, 600)
    assert (d["width"], d["height"]) == (800, 600)
    assert d["elements"][0]["x"] == pytest.approx(40.0)
    assert d["elements"][0]["font_size"] == 80


def test_history_undo_redo():
    h = History(blank_design())
    assert not h.can_undo
    h.push(sample_design())
    assert h.can_undo
    back = h.undo()
    assert back["elements"] == []
    assert h.can_redo
    fwd = h.redo()
    assert len(fwd["elements"]) == 4


def test_store_crud(tmp_path):
    store = DesignStore(str(tmp_path / "test.db"))
    d = store.save(sample_design())
    assert store.get(d["id"])["name"] == "Test"
    assert len(store.list_all()) == 1
    d["name"] = "Renamed"
    store.save(d)
    assert store.get(d["id"])["name"] == "Renamed"
    assert store.delete(d["id"]) is True
    assert store.get(d["id"]) is None


def test_bgremove_fallback_white_background():
    # solid white image with a red square in the middle
    img = Image.new("RGB", (50, 50), "white")
    px = img.load()
    for y in range(20, 30):
        for x in range(20, 30):
            px[x, y] = (255, 0, 0)
    buf = io.BytesIO(); img.save(buf, "PNG")
    out, method = remove_background(buf.getvalue())
    assert method in ("rembg", "pillow-fallback")
    result = Image.open(io.BytesIO(out))
    assert result.mode == "RGBA"
    assert result.getpixel((0, 0))[3] == 0  # corner transparent
    assert result.getpixel((25, 25))[3] == 255  # red square kept


def test_api_endpoints():
    from fastapi.testclient import TestClient
    from design_studio.main import app
    with TestClient(app) as client:
        assert client.get("/api/health").json()["status"] == "ok"
        tpl = client.get("/api/templates").json()
        assert len(tpl) == 8
        assert client.get("/api/templates/nope").status_code == 404
        r = client.post("/api/render", json=sample_design())
        assert r.status_code == 200 and r.headers["content-type"] == "image/png"
        assert Image.open(io.BytesIO(r.content)).size == (400, 300)
        r = client.post("/api/export?format=pdf", json=sample_design())
        assert r.status_code == 200 and r.content[:4] == b"%PDF"
        r = client.post("/api/export?format=gif", json=sample_design())
        assert r.status_code == 400
        # save + list + get + delete via API
        saved = client.post("/api/designs", json=sample_design()).json()
        assert client.get(f"/api/designs/{saved['id']}").status_code == 200
        assert any(x["id"] == saved["id"] for x in client.get("/api/designs").json())
        assert client.delete(f"/api/designs/{saved['id']}").status_code == 200


def test_api_remove_bg_endpoint():
    from fastapi.testclient import TestClient
    from design_studio.main import app
    img = Image.new("RGB", (40, 40), "white")
    buf = io.BytesIO(); img.save(buf, "PNG")
    with TestClient(app) as client:
        r = client.post("/api/remove-bg", files={"file": ("test.png", buf.getvalue(), "image/png")})
        assert r.status_code == 200
        assert r.headers.get("X-Remove-Method") in ("rembg", "pillow-fallback")


def test_image_element_renders():
    red = Image.new("RGB", (10, 10), "red")
    buf = io.BytesIO(); red.save(buf, "PNG")
    data = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    d = validate_design({"width": 200, "height": 200, "elements": [
        {"type": "image", "x": 50, "y": 50, "w": 100, "h": 100, "data": data}]})
    img = render_design(d)
    assert img.getpixel((100, 100))[0] > 200
