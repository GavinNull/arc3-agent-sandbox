"""Predictive model for the grid maze game (level 1 exploration).

Hypothesis:
- Grid is 64x64. Two mirrored maze "rooms": left room background=11(B), right room=12(C).
  Corridors (walkable) = 5. Two 5x5 "player" blocks = 10, one per room, always on corridor cells.
- ACTION1..4 = move both blocks simultaneously up/down/left/right by 5 cells (block size).
  Move happens independently per block (per-room) based on whether destination 5x5 area
  is fully within corridor (all cells == 5, treating block's own old footprint as corridor).
  If blocked, that block doesn't move (partial move: one block might move while other doesn't,
  if maze shapes differ per room -- though rooms are mirrored so likely symmetric, but let's not
  assume).
- ACTION5 = no-op (confirmed).
- ACTION6(x,y) = click, not yet understood.

This module provides:
  block_positions(grid) -> list of (r0,c0) top-left corners of 5x5 blocks of value 10
  maze_static(grid) -> grid with 10 replaced by 5 (reconstructed background)
  predict_move(grid, action) -> predicted next grid
"""
from __future__ import annotations
import json
from pathlib import Path

SCRATCH = Path(__file__).resolve().parent
STATES = SCRATCH / "states"

BLOCK_VAL = 10
CORRIDOR = 5

DIRS = {
    "ACTION1": (-5, 0),  # up
    "ACTION2": (5, 0),   # down
    "ACTION3": (0, -5),  # left
    "ACTION4": (0, 5),   # right
}


def find_blocks(grid):
    """Find all 5x5 axis-aligned solid blocks of BLOCK_VAL. Returns list of (r0,c0)."""
    seen = set()
    blocks = []
    n = len(grid)
    for r in range(n):
        for c in range(len(grid[0])):
            if grid[r][c] == BLOCK_VAL and (r, c) not in seen:
                # check if (r,c) could be top-left of a 5x5 block
                if r + 5 <= n and c + 5 <= len(grid[0]):
                    is_block = all(
                        grid[r + dr][c + dc] == BLOCK_VAL
                        for dr in range(5) for dc in range(5)
                    )
                    if is_block:
                        # (r,c) not in `seen` (outer loop guarantee) means no
                        # already-found block claims this cell, so this is a
                        # genuine new block's top-left -- even if it's directly
                        # adjacent (touching, non-overlapping) to another block.
                        blocks.append((r, c))
                        for dr in range(5):
                            for dc in range(5):
                                seen.add((r + dr, c + dc))
    return blocks


def region_all(grid, r0, c0, val_pred):
    n = len(grid)
    m = len(grid[0])
    for dr in range(5):
        for dc in range(5):
            r, c = r0 + dr, c0 + dc
            if not (0 <= r < n and 0 <= c < m):
                return False
            if not val_pred(grid[r][c]):
                return False
    return True


def predict_move(grid, action):
    """Predict next grid for ACTION1-4. Returns new grid (deep copy).

    Rooms are mirrored left/right (split at col 32). Vertical moves (ACTION1/2)
    affect both blocks identically. Horizontal moves (ACTION3/4) are mirrored:
    the right-room block moves the OPPOSITE horizontal direction from the
    left-room block (verified against log entries 5,6,7,8).
    """
    if action not in DIRS:
        # ACTION5 no-op; ACTION6 unknown -> identity for now
        return [row[:] for row in grid]
    dr, dc = DIRS[action]
    new_grid = [row[:] for row in grid]
    blocks = find_blocks(grid)
    for (r0, c0) in blocks:
        eff_dc = dc
        if dc != 0 and c0 >= 32:
            eff_dc = -dc  # right room is mirrored horizontally
        nr, nc = r0 + dr, c0 + eff_dc
        # destination region must be fully corridor (5) -- cells currently part of
        # this block's own old footprint don't overlap since shift is exactly 5.
        def pred(v, r0=r0, c0=c0):
            return v == CORRIDOR
        if region_all(grid, nr, nc, pred):
            # clear old block -> corridor
            for dri in range(5):
                for dci in range(5):
                    new_grid[r0 + dri][c0 + dci] = CORRIDOR
            # set new block
            for dri in range(5):
                for dci in range(5):
                    new_grid[nr + dri][nc + dci] = BLOCK_VAL
    return new_grid


def load_state(h):
    return json.loads((STATES / f"{h}.json").read_text(encoding="utf-8"))
