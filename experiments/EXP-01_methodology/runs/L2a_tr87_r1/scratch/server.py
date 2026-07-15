"""Persistent process that keeps one gridenv session alive across many
short-lived Bash invocations. Polls scratch/cmd.jsonl for new command lines
(one JSON object per line: {"id": int, "action": "ACTION1", "x": null, "y": null}
or {"id": int, "action": "RESET"}), executes them against gridenv, and appends
the result to scratch/result.jsonl (one JSON object per line, matching id).

Usage: started once in background: python scratch/server.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.jsonl"
RESULT = HERE / "result.jsonl"
HISTORY = HERE / "history.jsonl"


def grid_summary(grid):
    vals = {}
    for row in grid:
        for v in row:
            vals[v] = vals.get(v, 0) + 1
    return vals


def frame_to_dict(f):
    return {
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "grid_summary": grid_summary(f.grids[-1]),
        "last_grid": f.grids[-1],
    }


def append_jsonl(path, obj):
    with open(path, "a", encoding="utf-8") as fh:
        json.dump(obj, fh)
        fh.write("\n")


def main():
    CMD.touch(exist_ok=True)
    RESULT.write_text("", encoding="utf-8")
    last_line = 0
    print("server ready", flush=True)
    while True:
        lines = CMD.read_text(encoding="utf-8").splitlines()
        if len(lines) > last_line:
            for line in lines[last_line:]:
                if not line.strip():
                    continue
                cmd = json.loads(line)
                action = cmd["action"]
                cid = cmd["id"]
                try:
                    if action == "RESET":
                        f = gridenv.reset()
                    elif action == "QUIT":
                        append_jsonl(RESULT, {"id": cid, "ok": True, "quit": True})
                        return
                    else:
                        f = gridenv.step(action, x=cmd.get("x"), y=cmd.get("y"))
                    out = {"id": cid, "ok": True, "action": action, **frame_to_dict(f)}
                    append_jsonl(HISTORY, out)
                    append_jsonl(RESULT, {k: v for k, v in out.items() if k != "last_grid"} | {"last_grid": out["last_grid"]})
                except Exception as e:
                    append_jsonl(RESULT, {"id": cid, "ok": False, "error": str(e)})
            last_line = len(lines)
        time.sleep(0.1)


if __name__ == "__main__":
    main()
