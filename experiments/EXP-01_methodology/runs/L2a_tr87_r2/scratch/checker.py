"""Rule-2 checker: validate predict.py against every recorded transition in
scratch/history.jsonl. Reports exact mismatches (which entry, which cells),
but never dumps full grids."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids
from predict import predict_shift, predict_toggle

hist = load_history()
n_ok = 0
n_unknown = 0
n_fail = 0
for i, e in enumerate(hist):
    action = e["action"]
    prev = e["prev_grid"]
    actual_next = e["next_grid"]
    count = e["action_count"]

    if action == "ACTION3":
        pred = predict_shift(prev, -1, count)
    elif action == "ACTION4":
        pred = predict_shift(prev, +1, count)
    elif action in ("ACTION1", "ACTION2"):
        pred = predict_toggle(prev, count)
    else:
        print(f"[{i}] action={action}: no model yet, skipping")
        n_unknown += 1
        continue

    if pred is None:
        print(f"[{i}] action={action}: prediction UNKNOWN (mask/slot not modeled), skipping")
        n_unknown += 1
        continue

    d = diff_grids(pred, actual_next)
    if not d:
        n_ok += 1
    else:
        n_fail += 1
        print(f"[{i}] action={action}: MISMATCH, {len(d)} cells differ (predicted vs actual):")
        for r, c, pv, av in d[:15]:
            print(f"     ({r},{c}): predicted={pv} actual={av}")

print(f"\nSummary: {n_ok} OK, {n_fail} MISMATCH, {n_unknown} unknown/skipped, total={len(hist)}")
