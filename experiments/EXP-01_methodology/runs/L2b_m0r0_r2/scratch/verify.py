"""Replay scratch/log.jsonl and check model.predict_move against real transitions."""
from __future__ import annotations
import json
from pathlib import Path
import sys

SCRATCH = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRATCH))
import model  # noqa

LOG = SCRATCH / "log.jsonl"


def entries():
    out = []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if "kind" in e:
            action = "RESET" if e["kind"] == "reset" else e["action"]
            out.append({
                "action": action, "params": e.get("params", {}),
                "before_hash": e.get("before_hash"), "after_hash": e.get("after_hash"),
            })
        else:
            b, a = e.get("before"), e.get("after")
            out.append({
                "action": e["action"], "params": e.get("params", {}),
                "before_hash": b["grid_hash"] if b else None,
                "after_hash": a["grid_hash"] if a else None,
            })
    return out


def main():
    n_pass = n_fail = n_skip = 0
    fails = []
    for i, e in enumerate(entries()):
        if e["action"] in ("RESET",) or e["before_hash"] is None or e["after_hash"] is None:
            n_skip += 1
            continue
        if e["action"] not in model.DIRS:
            n_skip += 1
            continue
        try:
            g1 = model.load_state(e["before_hash"])
            g2 = model.load_state(e["after_hash"])
        except FileNotFoundError:
            n_skip += 1
            continue
        pred = model.predict_move(g1, e["action"])
        # mask known noise cells (corner counter-ish pixels, unrelated to maze model)
        # Rows 0 and 63 contain a moving "action counter" overlay pixel unrelated
        # to the maze/block mechanics -- mask entire border rows out of comparison.
        diffs = []
        for r in range(1, 63):
            for c in range(64):
                if pred[r][c] != g2[r][c]:
                    diffs.append((r, c, pred[r][c], g2[r][c]))
        if not diffs:
            n_pass += 1
        else:
            n_fail += 1
            fails.append((i, e, diffs[:10], len(diffs)))
    print(f"PASS={n_pass} FAIL={n_fail} SKIP={n_skip}")
    for i, e, diffs, ndiff in fails[:5]:
        print(f"[{i}] action={e['action']} ndiff={ndiff} sample={diffs}")


if __name__ == "__main__":
    main()
