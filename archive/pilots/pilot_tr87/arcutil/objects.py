"""Connected-component object extraction and cross-frame object tracking.

Deterministic. Objects are 4-connected same-color regions, excluding the
background color (the most frequent color; ties broken by lower color value).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

import numpy as np


@dataclass
class Obj:
    id: int  # persistent id across frames (assigned by ObjectTracker)
    color: int
    cells: frozenset  # set of (r, c)
    bbox: tuple  # (r0, c0, r1, c1) inclusive
    shape_hash: str = ""
    uncertain: bool = False  # True when cross-frame identity could not be resolved

    def __post_init__(self):
        if not self.shape_hash:
            self.shape_hash = shape_hash_of(self.cells)

    @property
    def top_left(self) -> tuple:
        return (self.bbox[0], self.bbox[1])

    @property
    def size(self) -> tuple:
        return (self.bbox[2] - self.bbox[0] + 1, self.bbox[3] - self.bbox[1] + 1)

    @property
    def area(self) -> int:
        return len(self.cells)


def shape_hash_of(cells) -> str:
    """Hash of the normalized cell set (translation-invariant)."""
    r0 = min(r for r, _ in cells)
    c0 = min(c for _, c in cells)
    norm = sorted((r - r0, c - c0) for r, c in cells)
    h = hashlib.sha256(repr(norm).encode("utf-8"))
    return h.hexdigest()[:8]


def background_color(grid: np.ndarray) -> int:
    vals, counts = np.unique(grid, return_counts=True)
    order = np.lexsort((vals, -counts))  # most frequent first, then lowest value
    return int(vals[order[0]])


def extract_objects(grid: np.ndarray, bg: int | None = None) -> list:
    """Extract 4-connected same-color components, excluding background.

    Returns Obj list with local ids 0..n-1 in scan order (deterministic).
    """
    if bg is None:
        bg = background_color(grid)
    h, w = grid.shape
    visited = np.zeros((h, w), dtype=bool)
    out = []
    next_id = 0
    for r in range(h):
        for c in range(w):
            if visited[r, c] or grid[r, c] == bg:
                continue
            color = int(grid[r, c])
            stack = [(r, c)]
            visited[r, c] = True
            cells = []
            while stack:
                cr, cc = stack.pop()
                cells.append((cr, cc))
                for nr, nc in ((cr - 1, cc), (cr + 1, cc), (cr, cc - 1), (cr, cc + 1)):
                    if 0 <= nr < h and 0 <= nc < w and not visited[nr, nc] and grid[nr, nc] == color:
                        visited[nr, nc] = True
                        stack.append((nr, nc))
            rs = [x for x, _ in cells]
            cs = [x for _, x in cells]
            out.append(Obj(id=next_id, color=color, cells=frozenset(cells),
                           bbox=(min(rs), min(cs), max(rs), max(cs))))
            next_id += 1
    return out


class ObjectTracker:
    """Assigns persistent ids to objects across consecutive frames.

    Greedy matching: exact (color, shape_hash) pairs matched by nearest
    top-left distance. Ambiguous matches (multiple candidates at equal
    distance) are matched deterministically but flagged uncertain.
    Unmatched new objects get fresh ids.
    """

    def __init__(self):
        self._next_id = 1
        self._prev: list = []

    def update(self, objs: list) -> list:
        """Relabel objs with persistent ids; returns the same list mutated."""
        prev_pool = list(self._prev)
        used = set()
        for o in objs:
            cands = [p for p in prev_pool
                     if p.id not in used and p.color == o.color and p.shape_hash == o.shape_hash]
            if cands:
                dists = sorted(
                    (abs(p.top_left[0] - o.top_left[0]) + abs(p.top_left[1] - o.top_left[1]), p.id, p)
                    for p in cands
                )
                best = dists[0]
                o.id = best[2].id
                o.uncertain = len(dists) > 1 and dists[1][0] == best[0]
                used.add(o.id)
            else:
                o.id = self._next_id
                self._next_id += 1
        self._prev = objs
        return objs
