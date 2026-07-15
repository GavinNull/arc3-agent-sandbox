"""Print per-row value histogram summary (compact) for the current reset grid."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gridenv
from collections import Counter

f = gridenv.reset()
grid = f.grids[-1]
for r, row in enumerate(grid):
    cnt = Counter(row)
    # compact repr, skip if trivial single value
    items = ",".join(f"{v}:{c}" for v, c in sorted(cnt.items()))
    print(f"row {r:2d}: {items}")
