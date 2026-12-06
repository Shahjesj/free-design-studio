# Free Design Studio

A **free, local, open-source design studio** — the free alternative to Canva Pro
(~$15/month). Make social posts, posters, presentation slides and resumes in
your browser, with no account, no subscription and no uploads to a cloud.

> **Not affiliated with Canva.** This is original code, an original interface
> and original templates, inspired by the *idea* of a canvas design tool.
> No Canva branding, templates or assets are used or copied.

## Features

- **Canvas editor** — drag elements, resize them, change text, colours and fonts
- **8 built-in original templates**: social post (x2), poster (x2), presentation
  slide (x2), resume, quote card
- **Text, rectangles, ellipses, lines and images** (upload your own PNG/JPG)
- **Undo / redo** (Ctrl+Z / Ctrl+Shift+Z, plus buttons)
- **Background removal** — local `rembg` when installed; otherwise a
  Pillow-based solid-background remover (see *Limitations*)
- **Export** — PNG, JPG and multi-design PDF, at the design's real size
  (e.g. 1080x1080 social posts, 1920x1080 slides, A4 resume)
- **Save designs locally** — SQLite database, no account, your files stay
  on your computer
- **Resize** a design to any preset (1080x1080, 1080x1350, 1920x1080,
  1200x628, A4) — elements scale proportionally

## Install

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Optional, for AI background removal:

```bash
.venv/bin/pip install rembg onnxruntime
```

## Run

```bash
./run.sh        # macOS / Linux — opens http://127.0.0.1:8000
run.bat         # Windows
# or:
.venv/bin/python -m design_studio.main
```

Then open <http://127.0.0.1:8000> in your browser.

## How to use

1. Pick a template on the left, or start blank.
2. Click an element to select it, drag it to move it, drag its corner
   handle to resize it.
3. Edit text, font size, colour and fill in the right-hand panel.
4. Add text / shape / image from the toolbar. Upload an image, or use
   **Remove background** on an uploaded image.
5. **Undo / Redo** any change. **Save** stores the design locally.
6. **Export PNG / JPG / PDF** downloads the finished design.

## API

| Endpoint | What it does |
|---|---|
| `GET /` | The editor (web UI) |
| `GET /api/templates` | List of built-in templates |
| `GET /api/templates/{id}` | One template as a design |
| `POST /api/render` | Render a design JSON to PNG |
| `POST /api/export?format=png\|jpg\|pdf` | Export a design |
| `POST /api/remove-bg` | Remove background from an uploaded image |
| `GET/POST /api/designs` | List / save designs |
| `GET/PUT/DELETE /api/designs/{id}` | Get / update / delete one design |
| `GET /api/health` | Health check |

## Samples

` samples/` holds real designs exported by the app itself:

- `social-post.png` — 1080x1080 social post
- `poster.png` — 1080x1350 event poster
- `slide.png` — 1920x1080 presentation slide
- `slide-content.png` and `resume.png` — two more templates

![Editor screenshot](docs/screenshot.png)

## Limitations (honest)

- **Background removal:** the Pillow fallback only removes a fairly uniform
  solid background (e.g. a white studio backdrop). It is *not* AI
  segmentation. Install `rembg` for real AI background removal.
- **Fonts:** the editor offers the fonts bundled with the system
  (DejaVu Sans / Serif / Mono). It does not ship Canva's font library.
- **No cloud / collaboration:** designs live in a local SQLite file.
  There is no team sharing, and no stock-photo library — upload your own
  images.
- **Rotation** is supported for rectangles, ellipses and text, but rotated
  images are not (they render unrotated).

## Tests

```bash
.venv/bin/python -m pytest tests/ -q
```

## Licence

MIT. Free forever.
