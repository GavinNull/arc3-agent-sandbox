import gridenv
import json
from pathlib import Path

OUT = Path(__file__).parent / "grid_dump.txt"

f = gridenv.step("ACTION5")  # hypothesized no-op, to peek current state without changing it
grid = f.grids[-1]
lines = []
lines.append(f"state={f.state} levels_completed={f.levels_completed} action_count={f.action_count} avail={f.available_actions}")
# value histogram
from collections import Counter
cnt = Counter()
for row in grid:
    cnt.update(row)
lines.append("value_counts=" + str(sorted(cnt.items())))
for r in range(64):
    lines.append("".join(str(v) if v!=0 else "." for v in grid[r]))
OUT.write_text("\n".join(lines), encoding="utf-8")
print("done", f.state, f.levels_completed, f.action_count)
