"""Undo / redo history stack (mirrored in the browser editor's JS)."""
from __future__ import annotations

import copy


class History:
    """Bounded undo/redo stack over design snapshots."""

    def __init__(self, initial: dict, limit: int = 50):
        self.limit = limit
        self.past: list[dict] = []
        self.future: list[dict] = []
        self.current = copy.deepcopy(initial)

    def push(self, state: dict) -> None:
        self.past.append(copy.deepcopy(self.current))
        if len(self.past) > self.limit:
            self.past.pop(0)
        self.future.clear()
        self.current = copy.deepcopy(state)

    def undo(self) -> dict:
        if not self.past:
            return copy.deepcopy(self.current)
        self.future.append(copy.deepcopy(self.current))
        self.current = self.past.pop()
        return copy.deepcopy(self.current)

    def redo(self) -> dict:
        if not self.future:
            return copy.deepcopy(self.current)
        self.past.append(copy.deepcopy(self.current))
        self.current = self.future.pop()
        return copy.deepcopy(self.current)

    @property
    def can_undo(self) -> bool:
        return bool(self.past)

    @property
    def can_redo(self) -> bool:
        return bool(self.future)
