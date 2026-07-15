"""Replay log.jsonl (both schemas) and print diff summaries per transition."""
from __future__ import annotations
import json
from pathlib import Path
import sys

SCRATCH = Path(__file__).resolve().parent
STATES = SCRATCH / "states"
LOG = SCRATCH / "log.jsonl"

sys.path.insert(0, str(SCRATCH))
from view import diff, bounding_box_nonzero, render, value_counts  # noqa


def load(h):
    if h is None:
        return None
    return json.loads((STATES / f"{h}.json").read_text(encoding="utf-8"))


def entries():
    out = []
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        e = json.loads(line)
        if "kind" in e:
            action = "RESET" if e["kind"] == "reset" else e["action"]
            out.append({
                "action": action,
                "params": e.get("params", {}),
                "before_hash": e.get("before_hash"),
                "after_hash": e.get("after_hash"),
                "before_meta": None,
                "after_meta": {k: e[k] for k in ("state", "levels_completed", "win_levels", "available_actions", "action_count") if k in e},
            })
        else:
            b = e.get("before")
            a = e.get("after")
            out.append({
                "action": e["action"],
                "params": e.get("params", {}),
                "before_hash": b["grid_hash"] if b else None,
                "after_hash": a["grid_hash"] if a else None,
                "before_meta": b,
                "after_meta": a,
            })
    return out


if __name__ == "__main__":
    for i, e in enumerate(entries()):
        bh, ah = e["before_hash"], e["after_hash"]
        if bh is None or ah is None or e["action"] == "RESET":
            print(f"[{i}] {e['action']} params={e['params']} meta_after={e['after_meta']}")
            continue
        if bh == ah:
            print(f"[{i}] {e['action']} params={e['params']} NO CHANGE")
            continue
        g1 = load(bh)
        g2 = load(ah)
        d = diff(g1, g2)
        rows = sorted(set(x[0] for x in d))
        cols = sorted(set(x[1] for x in d))
        vold = sorted(set(x[2] for x in d))
        vnew = sorted(set(x[3] for x in d))
        print(f"[{i}] {e['action']} params={e['params']} -> {len(d)} cells changed rows={rows[:3]}..{rows[-3:] if rows else []} cols={cols[:3]}..{cols[-3:] if cols else []} old={vold} new={vnew} meta_after={e['after_meta']}")
