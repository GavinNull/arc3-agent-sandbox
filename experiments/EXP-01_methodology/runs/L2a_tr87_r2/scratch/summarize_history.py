"""Summarize scratch/history.jsonl without dumping full grids."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids

hist = load_history()
print("total transitions:", len(hist))
for i, e in enumerate(hist):
    d = diff_grids(e["prev_grid"], e["next_grid"])
    print(f"[{i}] action={e['action']} x={e.get('x')} y={e.get('y')} state={e['result_state']} "
          f"levels_completed={e['levels_completed']} action_count={e['action_count']} ndiffs={len(d)}")
