"""Frame utilities: hashing, (de)serialization. Grids are 2D numpy int arrays."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HASH_LEN = 8


def grid_hash(grid: np.ndarray) -> str:
    """Deterministic short hash of a grid (shape + contents)."""
    h = hashlib.sha256()
    h.update(str(grid.shape).encode("utf-8"))
    h.update(np.ascontiguousarray(grid, dtype=np.int16).tobytes())
    return h.hexdigest()[:HASH_LEN]


def save_frame(grid: np.ndarray, path: Path) -> str:
    """Save grid as JSON list-of-lists. Returns the grid hash."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(grid.tolist(), separators=(",", ":")), encoding="utf-8")
    return grid_hash(grid)


def load_frame(path: Path) -> np.ndarray:
    return np.array(json.loads(path.read_text(encoding="utf-8")), dtype=np.int16)


def last_grid(frame_layers: list) -> np.ndarray:
    """Extract the final grid from a FrameData 'frame' field.

    The SDK returns a list of grids (animation frames within one action);
    the last one is the resulting state. Accepts ndarrays or nested lists.
    """
    if not frame_layers:
        raise ValueError("empty frame list")
    g = frame_layers[-1]
    return np.array(g, dtype=np.int16)
