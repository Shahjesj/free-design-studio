"""Local SQLite store for saved designs."""
from __future__ import annotations

import json
import os
import sqlite3

from .models import validate_design

SCHEMA = """
CREATE TABLE IF NOT EXISTS designs (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    data TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""


class DesignStore:
    def __init__(self, path: str = "designs.db"):
        self.path = path
        os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.execute(SCHEMA)
        self.conn.commit()

    def save(self, design: dict) -> dict:
        d = validate_design(design)
        self.conn.execute(
            "INSERT INTO designs (id, name, data) VALUES (?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET name=excluded.name, data=excluded.data, "
            "updated_at=CURRENT_TIMESTAMP",
            (d["id"], d["name"], json.dumps(d)),
        )
        self.conn.commit()
        return d

    def get(self, design_id: str) -> dict | None:
        row = self.conn.execute(
            "SELECT data FROM designs WHERE id=?", (design_id,)).fetchone()
        return json.loads(row[0]) if row else None

    def list_all(self) -> list[dict]:
        rows = self.conn.execute(
            "SELECT data FROM designs ORDER BY updated_at DESC").fetchall()
        return [json.loads(r[0]) for r in rows]

    def delete(self, design_id: str) -> bool:
        cur = self.conn.execute("DELETE FROM designs WHERE id=?", (design_id,))
        self.conn.commit()
        return cur.rowcount > 0
