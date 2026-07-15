import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from util import load_history, diff_grids

idx = int(sys.argv[1])
hist = load_history()
e = hist[idx]
d = diff_grids(e["prev_grid"], e["next_grid"])
print("action:", e["action"], "ndiffs:", len(d))
for r, c, a, b in d:
    print(f"  ({r},{c}): {a} -> {b}")
