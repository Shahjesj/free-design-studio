"""Built-in original templates (no Canva assets — all drawn from scratch)."""
from __future__ import annotations

from .models import validate_design


def _el(type_, x, y, w, h, **kw):
    d = {"type": type_, "x": x, "y": y, "w": w, "h": h}
    d.update(kw)
    return d


def _text(x, y, w, h, text, size, color="#111111", bold=False, font="sans", align="left"):
    return _el("text", x, y, w, h, text=text, font_size=size, color=color,
               bold=bold, font=font, align=align)


TEMPLATES = [
    {
        "id": "social-bold",
        "name": "Bold Social Post",
        "kind": "Social post",
        "width": 1080, "height": 1080, "background": "#0F172A",
        "elements": [
            _el("rect", 0, 0, 1080, 24, fill="#F59E0B"),
            _el("ellipse", 780, -120, 420, 420, fill="#F59E0B"),
            _text(80, 300, 920, 140, "BIG IDEA,", 110, "#FFFFFF", bold=True),
            _text(80, 440, 920, 130, "SMALL BUDGET.", 100, "#F59E0B", bold=True),
            _text(80, 610, 800, 90, "Free tools can do the job.", 48, "#CBD5E1"),
            _el("rect", 80, 760, 320, 90, fill="#F59E0B"),
            _text(80, 778, 320, 60, "START FREE", 40, "#0F172A", bold=True, align="center"),
        ],
    },
    {
        "id": "social-sale",
        "name": "Sale Announcement",
        "kind": "Social post",
        "width": 1080, "height": 1080, "background": "#FEF3C7",
        "elements": [
            _el("ellipse", -100, 800, 500, 500, fill="#F59E0B"),
            _text(80, 120, 920, 100, "WEEKEND SALE", 96, "#92400E", bold=True),
            _text(80, 260, 920, 200, "50% OFF", 200, "#DC2626", bold=True),
            _text(80, 500, 920, 80, "Everything in store. No code needed.", 44, "#78350F"),
            _el("rect", 80, 620, 400, 100, fill="#111111"),
            _text(80, 645, 400, 60, "SHOP NOW", 44, "#FFFFFF", bold=True, align="center"),
        ],
    },
    {
        "id": "poster-event",
        "name": "Event Poster",
        "kind": "Poster",
        "width": 1080, "height": 1350, "background": "#FFFFFF",
        "elements": [
            _el("rect", 0, 0, 1080, 800, fill="#1E40AF"),
            _text(80, 90, 920, 90, "LIVE IN CONCERT", 56, "#BFDBFE", bold=True),
            _text(80, 200, 920, 570, "THE\nNIGHT\nLIGHTS", 150, "#FFFFFF", bold=True),
            _text(80, 860, 920, 80, "Saturday, 14 June  •  7 PM", 48, "#1E293B", bold=True),
            _text(80, 960, 920, 80, "City Hall Grounds, Main Street", 44, "#475569"),
            _el("line", 80, 1090, 920, 6, color="#1E40AF", thickness=6),
            _text(80, 1140, 920, 80, "Tickets from $15  •  All ages welcome", 44, "#1E293B"),
        ],
    },
    {
        "id": "poster-quote",
        "name": "Quote Poster",
        "kind": "Poster",
        "width": 1080, "height": 1350, "background": "#111827",
        "elements": [
            _text(100, 320, 880, 200, "“", 260, "#F59E0B", bold=True),
            _text(100, 520, 880, 400, "Do the work.\nThe rest follows.", 110, "#F9FAFB", bold=True),
            _el("rect", 100, 980, 180, 12, fill="#F59E0B"),
            _text(100, 1040, 880, 70, "— A MAKER'S NOTE", 40, "#9CA3AF"),
        ],
    },
    {
        "id": "slide-title",
        "name": "Title Slide",
        "kind": "Presentation",
        "width": 1920, "height": 1080, "background": "#FFFFFF",
        "elements": [
            _el("rect", 0, 0, 90, 1080, fill="#0EA5E9"),
            _text(200, 300, 1500, 160, "Our Big Idea", 160, "#0F172A", bold=True),
            _text(200, 500, 1500, 90, "A short pitch, told clearly.", 64, "#475569"),
            _el("rect", 200, 660, 320, 10, fill="#0EA5E9"),
            _text(200, 720, 1500, 70, "Presented by Shakhar Deb  •  2026", 44, "#64748B"),
        ],
    },
    {
        "id": "slide-content",
        "name": "Content Slide",
        "kind": "Presentation",
        "width": 1920, "height": 1080, "background": "#F8FAFC",
        "elements": [
            _text(140, 100, 1600, 110, "Three things that matter", 96, "#0F172A", bold=True),
            _el("rect", 140, 280, 520, 560, fill="#FFFFFF"),
            _el("rect", 720, 280, 520, 560, fill="#FFFFFF"),
            _el("rect", 1300, 280, 520, 560, fill="#FFFFFF"),
            _text(180, 320, 440, 90, "01", 72, "#0EA5E9", bold=True),
            _text(180, 420, 440, 180, "Fast to build", 56, "#0F172A", bold=True),
            _text(180, 540, 440, 200, "Ship the first version in a day.", 40, "#475569"),
            _text(760, 320, 440, 90, "02", 72, "#F59E0B", bold=True),
            _text(760, 420, 440, 180, "Free to run", 56, "#0F172A", bold=True),
            _text(760, 540, 440, 200, "No subscription. Local first.", 40, "#475569"),
            _text(1340, 320, 440, 90, "03", 72, "#22C55E", bold=True),
            _text(1340, 420, 440, 180, "Yours to keep", 56, "#0F172A", bold=True),
            _text(1340, 540, 440, 200, "Export and share anywhere.", 40, "#475569"),
        ],
    },
    {
        "id": "resume-modern",
        "name": "Modern Resume",
        "kind": "Resume",
        "width": 794, "height": 1123, "background": "#FFFFFF",
        "elements": [
            _el("rect", 0, 0, 794, 180, fill="#0F172A"),
            _text(50, 45, 700, 70, "SHAKHAR DEB", 56, "#FFFFFF", bold=True),
            _text(50, 115, 700, 50, "Python Developer  •  shakhardeb2@gmail.com", 30, "#CBD5E1"),
            _text(50, 220, 700, 50, "SUMMARY", 32, "#0F172A", bold=True),
            _text(50, 270, 700, 90, "Python-focused developer building web apps, APIs and AI tools.", 30, "#334155"),
            _text(50, 390, 700, 50, "EXPERIENCE", 32, "#0F172A", bold=True),
            _text(50, 440, 700, 50, "Founder-developer — ClingoHub", 32, "#0F172A", bold=True),
            _text(50, 490, 700, 90, "Built 30+ browser tools and on-device AI features.", 30, "#334155"),
            _text(50, 610, 700, 50, "SKILLS", 32, "#0F172A", bold=True),
            _text(50, 660, 700, 90, "Python  •  Django  •  FastAPI  •  SQL  •  JavaScript", 30, "#334155"),
            _text(50, 770, 700, 50, "EDUCATION", 32, "#0F172A", bold=True),
            _text(50, 820, 700, 50, "MCA, IGNOU (2025–2027)  •  BCA, 1st Division", 30, "#334155"),
        ],
    },
    {
        "id": "quote-card",
        "name": "Quote Card",
        "kind": "Social post",
        "width": 1080, "height": 1080, "background": "#F59E0B",
        "elements": [
            _el("ellipse", 700, 700, 500, 500, fill="#FFFFFF"),
            _text(90, 330, 900, 300, "Start where\nyou are.", 130, "#111827", bold=True),
            _text(90, 680, 900, 70, "Use what you have.", 52, "#451A03"),
        ],
    },
]


def list_templates() -> list[dict]:
    return [{
        "id": t["id"], "name": t["name"], "kind": t["kind"],
        "width": t["width"], "height": t["height"],
    } for t in TEMPLATES]


def get_template(template_id: str) -> dict:
    for t in TEMPLATES:
        if t["id"] == template_id:
            return validate_design({
                "name": t["name"], "width": t["width"], "height": t["height"],
                "background": t["background"], "elements": t["elements"],
            })
    raise KeyError(template_id)
