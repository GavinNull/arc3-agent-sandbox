"""Persistent game server: polls scratch/cmd.json, executes, writes scratch/res.json."""
import json, time, sys, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv

SCR = Path(__file__).resolve().parent
CMD = SCR / "cmd.json"
RES = SCR / "res.json"

def hist_of(grid):
    h = {}
    for row in grid:
        for v in row:
            h[v] = h.get(v, 0) + 1
    return h

def grid_to_lines(grid):
    return ["".join(format(v, "x") for v in row) for row in grid]

def diff_cells(a, b):
    d = []
    for r in range(64):
        if a[r] != b[r]:
            for c in range(64):
                if a[r][c] != b[r][c]:
                    d.append((r, c, a[r][c], b[r][c]))
    return d

last_grid = [None]

def summarize(f, want_full):
    g = f.grids[-1]
    out = {
        "state": f.state, "levels": f.levels_completed, "win_levels": f.win_levels,
        "avail": f.available_actions, "count": f.action_count,
        "hist": hist_of(g), "nframes": len(f.grids),
    }
    if last_grid[0] is not None and not want_full:
        d = diff_cells(last_grid[0], g)
        if len(d) <= 400:
            out["diff"] = d
        else:
            out["diff_n"] = len(d)
            out["full"] = grid_to_lines(g)
    if want_full or ("diff" not in out and "full" not in out):
        out["full"] = grid_to_lines(g)
    last_grid[0] = [row[:] for row in g]
    return out

def main():
    seen = -1
    while True:
        try:
            if CMD.exists():
                data = json.loads(CMD.read_text())
                if data["id"] != seen:
                    seen = data["id"]
                    results = []
                    for c in data["cmds"]:
                        try:
                            if c[0] == "reset":
                                f = gridenv.reset()
                                results.append(summarize(f, c[-1] == "full"))
                            elif c[0] == "step":
                                kw = {}
                                if len(c) >= 4 and isinstance(c[2], int):
                                    kw = {"x": c[2], "y": c[3]}
                                f = gridenv.step(c[1], **kw)
                                results.append(summarize(f, c[-1] == "full"))
                            elif c[0] == "baseline":
                                results.append({"baseline": gridenv.baseline()})
                            elif c[0] == "quit":
                                RES.write_text(json.dumps({"id": seen, "results": results + ["bye"]}))
                                return
                        except Exception as e:
                            results.append({"error": str(e), "tb": traceback.format_exc()[-500:]})
                            break
                    RES.write_text(json.dumps({"id": seen, "results": results}))
        except Exception:
            (SCR / "server_err.txt").write_text(traceback.format_exc())
        time.sleep(0.15)

if __name__ == "__main__":
    main()
