"""Free Design Studio — FastAPI backend + static editor."""
from __future__ import annotations

import io
import os

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles

from .bgremove import remove_background
from .models import PRESETS, blank_design, resize_design, validate_design
from .render import export_bytes
from .store import DesignStore
from .templates import get_template, list_templates

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC = os.path.join(BASE, "static")

app = FastAPI(title="Free Design Studio", version="1.0.0")
store = DesignStore(os.path.join(BASE, "designs.db"))


@app.get("/api/health")
def health():
    return {"status": "ok", "app": "free-design-studio"}


@app.get("/api/templates")
def templates():
    return list_templates()


@app.get("/api/templates/{template_id}")
def template(template_id: str):
    try:
        return get_template(template_id)
    except KeyError:
        raise HTTPException(404, "template not found")


@app.get("/api/presets")
def presets():
    return {k: {"width": v[0], "height": v[1]} for k, v in PRESETS.items()}


@app.post("/api/render")
def render(design: dict):
    try:
        data = export_bytes(design, "png")
    except ValueError as e:
        raise HTTPException(400, str(e))
    return Response(content=data, media_type="image/png")


@app.post("/api/export")
def export(design: dict, format: str = "png"):
    try:
        data = export_bytes(design, format)
    except ValueError as e:
        raise HTTPException(400, str(e))
    media = {"png": "image/png", "jpg": "image/jpeg", "pdf": "application/pdf"}[format.lower()]
    return Response(content=data, media_type=media,
                    headers={"Content-Disposition": f'attachment; filename="design.{format.lower()}"'})


@app.post("/api/resize")
def resize(design: dict, width: int, height: int):
    try:
        return resize_design(design, width, height)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/api/remove-bg")
async def remove_bg(file: UploadFile = File(...)):
    raw = await file.read()
    if len(raw) > 10 * 1024 * 1024:
        raise HTTPException(400, "image too large (max 10 MB)")
    try:
        out, method = remove_background(raw)
    except Exception as e:
        raise HTTPException(400, f"could not process image: {e}")
    return Response(content=out, media_type="image/png",
                    headers={"X-Remove-Method": method})


@app.get("/api/designs")
def list_designs():
    return store.list_all()


@app.post("/api/designs")
def save_design(design: dict):
    try:
        return store.save(design)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/api/designs/{design_id}")
def get_design(design_id: str):
    d = store.get(design_id)
    if d is None:
        raise HTTPException(404, "design not found")
    return d


@app.put("/api/designs/{design_id}")
def update_design(design_id: str, design: dict):
    design["id"] = design_id
    try:
        return store.save(design)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.delete("/api/designs/{design_id}")
def delete_design(design_id: str):
    if not store.delete(design_id):
        raise HTTPException(404, "design not found")
    return {"deleted": True}


@app.get("/api/blank")
def blank(width: int = 1080, height: int = 1080):
    return blank_design(width, height)


if os.path.isdir(STATIC):
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.get("/")
    def index():
        return FileResponse(os.path.join(STATIC, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("design_studio.main:app", host="127.0.0.1", port=8000)
