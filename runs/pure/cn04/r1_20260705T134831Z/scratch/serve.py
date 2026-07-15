"""Persistent game server: polls cmd.json, executes, writes out.json."""
import json
import sys
import time
import traceback
from pathlib import Path

WS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WS))
import gridenv

SC = Path(__file__).resolve().parent
CMD = SC / "cmd.json"
OUT = SC / "out.json"

HEX = "0123456789abcdef"
prev_grid = None


def render(grid):
    return ["".join(HEX[c] for c in row) for row in grid]


def summarize(f):
    global prev_grid
    g = f.grids[-1]
    diffs = []
    if prev_grid is not None:
        for r in range(64):
            for c in range(64):
                if g[r][c] != prev_grid[r][c]:
                    diffs.append((r, c, prev_grid[r][c], g[r][c]))
    counts = {}
    for row in g:
        for v in row:
            counts[v] = counts.get(v, 0) + 1
    res = {
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "n_frames": len(f.grids),
        "color_counts": counts,
        "n_diffs": len(diffs),
        "diffs": diffs[:200],
        "grid": render(g),
    }
    prev_grid = [row[:] for row in g]
    return res


def main():
    last_id = -1
    while True:
        try:
            if CMD.exists():
                try:
                    cmd = json.loads(CMD.read_text(encoding="utf-8"))
                except Exception:
                    time.sleep(0.05)
                    continue
                if cmd.get("id", -1) != last_id:
                    last_id = cmd["id"]
                    results = []
                    for op in cmd.get("ops", []):
                        try:
                            if op["op"] == "quit":
                                OUT.write_text(json.dumps({"id": last_id, "results": results}), encoding="utf-8")
                                return
                            elif op["op"] == "reset":
                                results.append(summarize(gridenv.reset()))
                            elif op["op"] == "baseline":
                                results.append({"baseline": gridenv.baseline()})
                            elif op["op"] == "step":
                                results.append(summarize(gridenv.step(op["action"], x=op.get("x"), y=op.get("y"))))
                        except Exception as e:
                            results.append({"error": str(e), "tb": traceback.format_exc()})
                            break
                    OUT.write_text(json.dumps({"id": last_id, "results": results}), encoding="utf-8")
        except Exception:
            traceback.print_exc()
        time.sleep(0.05)


if __name__ == "__main__":
    main()
