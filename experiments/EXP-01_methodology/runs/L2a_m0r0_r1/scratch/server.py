"""Long-lived driver process.

The underlying game wrapper lives only in process memory, so every action
must be executed inside the SAME python process as the initial reset().
This script keeps that one process alive and takes commands via a simple
file-based queue (cmd.json -> resp.json), polled locally.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gridenv

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.json"
RESP = HERE / "resp.json"
HIST = HERE / "history.jsonl"

last_grid = None
last_cmd_id = -1


def grid_diff(before, after):
    if before is None:
        return None
    diffs = []
    for r in range(64):
        for c in range(64):
            if before[r][c] != after[r][c]:
                diffs.append((r, c, before[r][c], after[r][c]))
    return diffs


def handle(cmd):
    global last_grid
    op = cmd["op"]
    if op == "reset":
        f = gridenv.reset()
    elif op == "step":
        kwargs = {}
        if cmd.get("x") is not None:
            kwargs["x"] = cmd["x"]
        if cmd.get("y") is not None:
            kwargs["y"] = cmd["y"]
        f = gridenv.step(cmd["action"], **kwargs)
    else:
        return {"error": f"unknown op {op}"}

    after = f.grids[-1]
    diffs = grid_diff(last_grid, after)
    result = {
        "op": op,
        "action": cmd.get("action"),
        "x": cmd.get("x"),
        "y": cmd.get("y"),
        "state": f.state,
        "levels_completed": f.levels_completed,
        "win_levels": f.win_levels,
        "available_actions": f.available_actions,
        "action_count": f.action_count,
        "num_frames": len(f.grids),
        "num_diff_cells": None if diffs is None else len(diffs),
        "diffs": None if diffs is None else diffs[:200],
        "grid": after,
    }
    last_grid = after
    with open(HIST, "a", encoding="utf-8") as fh:
        r = dict(result)
        r.pop("grid")  # keep history small; full grid saved separately if needed
        json.dump(r, fh)
        fh.write("\n")
    return result


def main():
    global last_cmd_id
    print("server ready", flush=True)
    while True:
        if CMD.exists():
            try:
                cmd = json.loads(CMD.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                time.sleep(0.05)
                continue
            if cmd.get("id") != last_cmd_id:
                last_cmd_id = cmd["id"]
                if cmd.get("op") == "stop":
                    RESP.write_text(json.dumps({"id": cmd["id"], "op": "stop", "ok": True}), encoding="utf-8")
                    break
                try:
                    result = handle(cmd)
                except Exception as e:  # noqa: BLE001
                    result = {"error": str(e)}
                result["id"] = cmd["id"]
                RESP.write_text(json.dumps(result), encoding="utf-8")
        time.sleep(0.05)


if __name__ == "__main__":
    main()
