"""Verified low-level prediction functions for ACTION1..ACTION4.

Discovered structure (see scratch/findings.md for narrative):
  - Row 48/49/59/60, columns starting at SLOT_STARTS = [15,22,29,36,43] (width 5)
    form a "highlighted slot" indicator: the currently-highlighted slot has
    0s at (48, c..c+4), (49,c), (49,c+4), (59,c), (59,c+4), (60,c..c+4);
    all other slots have 3s in those same positions.
  - ACTION3 moves the highlighted slot index DOWN by 1 (mod 5).
  - ACTION4 moves the highlighted slot index UP by 1 (mod 5).
  - Every action increments a per-level action counter. Whenever the new
    action_count is even, cell (63, 64 - action_count//2) flips from 1 to 4
    (a simple "ticks elapsed" overlay in row 63, unrelated to game logic).
  - ACTION1 / ACTION2 each toggle a FIXED set of cells (5<->7) inside the
    editable box at rows 51-57, within the column range of the CURRENTLY
    HIGHLIGHTED slot. ACTION1 and ACTION2 apply the exact same cell mask;
    they are exact inverses of each other (same cells, opposite direction
    each time, since 5<->7 is a 2-cycle). Which physical cells are in the
    mask is slot-specific (different per slot index) and was NOT reverse
    engineered cell-by-cell for all 5 slots (only slot 0 and slot 1 masks
    are known from real data so far) -- see findings.md.

This module predicts ONLY the mechanical parts (slot highlight shift +
counter tick) exactly. For ACTION1/ACTION2 it predicts the counter tick
and validates that diffs are confined to rows 51-57 within the highlighted
slot's column range, using the empirically recorded mask for that slot
when known; when the mask for a slot is unknown it returns None (checker
treats "unknown" separately from "mismatch").
"""
from __future__ import annotations
import copy

SLOT_STARTS = [15, 22, 29, 36, 43]
SLOT_WIDTH = 5

# Empirically recorded toggle masks per slot index, as (row, col) offsets
# from the slot's start column, gathered from scratch/history.jsonl.
# Populated by scratch/learn_masks.py; filled in below after verification.
KNOWN_MASKS = {
    0: [(52, 0), (52, 1), (52, 3), (52, 4), (53, 0), (53, 2), (53, 3),
        (54, 0), (54, 1), (54, 2), (55, 0), (56, 2), (56, 4)],
    1: [(52, 4), (53, 0), (53, 3), (53, 4), (54, 1), (54, 2), (54, 3),
        (55, 0), (55, 1), (55, 4), (56, 0)],
    2: [(52, 1), (52, 2), (52, 3), (52, 4), (53, 1), (53, 2), (53, 3),
        (53, 4), (54, 1), (54, 2), (54, 3), (54, 4), (55, 2), (55, 3),
        (55, 4)],
    3: [(52, 0), (52, 1), (53, 0), (53, 2), (55, 0), (55, 1), (55, 2),
        (55, 3), (56, 0), (56, 3)],
    4: [(52, 0), (52, 1), (52, 3), (53, 1), (53, 2), (55, 1), (56, 0)],
}


def find_highlight_slot(grid):
    """Return index (0..4) of the currently highlighted slot, based on row 48."""
    for i, s in enumerate(SLOT_STARTS):
        if grid[48][s] == 0:
            return i
    return None


def predict_shift(grid, delta, new_action_count):
    """Predict grid after ACTION3 (delta=-1) or ACTION4 (delta=+1)."""
    g = copy.deepcopy(grid)
    idx = find_highlight_slot(grid)
    if idx is None:
        return None
    new_idx = (idx + delta) % len(SLOT_STARTS)
    old_s = SLOT_STARTS[idx]
    new_s = SLOT_STARTS[new_idx]

    def set_slot(col_start, val):
        for cc in range(col_start, col_start + SLOT_WIDTH):
            g[48][cc] = val
            g[60][cc] = val
        g[49][col_start] = val
        g[49][col_start + SLOT_WIDTH - 1] = val
        g[59][col_start] = val
        g[59][col_start + SLOT_WIDTH - 1] = val

    set_slot(old_s, 3)
    set_slot(new_s, 0)

    if new_action_count % 2 == 0:
        col = 64 - new_action_count // 2
        if 0 <= col < 64:
            g[63][col] = 4
    return g


def predict_toggle(grid, new_action_count):
    """Predict grid after ACTION1/ACTION2 (toggle 5<->7 in the known mask for
    the currently highlighted slot). Returns None if the slot's mask is
    unknown (cannot predict)."""
    idx = find_highlight_slot(grid)
    if idx is None or idx not in KNOWN_MASKS:
        return None
    g = copy.deepcopy(grid)
    s = SLOT_STARTS[idx]
    for (r, dc) in KNOWN_MASKS[idx]:
        c = s + dc
        v = g[r][c]
        if v == 5:
            g[r][c] = 7
        elif v == 7:
            g[r][c] = 5
        # else: leave unchanged (shouldn't happen if mask is correct)

    if new_action_count % 2 == 0:
        col = 64 - new_action_count // 2
        if 0 <= col < 64:
            g[63][col] = 4
    return g
