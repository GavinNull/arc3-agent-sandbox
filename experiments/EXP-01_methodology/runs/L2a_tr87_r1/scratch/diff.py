"""Compare the last two entries of history.jsonl (or two given indices) and
print a compact diff: which cells changed, old->new value, plus row/col bbox.
Usage: python scratch/diff.py [idx_a] [idx_b]   (default: last two lines)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HIST = HERE / "history.jsonl"


def load_all():
    lines = HIST.read_text(encoding="utf-8").strip().split("\n")
    return [json.loads(l) for l in lines if l.strip()]


def main():
    data = load_all()
    if len(sys.argv) >= 3:
        a, b = int(sys.argv[1]), int(sys.argv[2])
    else:
        a, b = len(data) - 2, len(data) - 1
    da, db = data[a], data[b]
    ga, gb = da["last_grid"], db["last_grid"]
    changes = []
    for r in range(64):
        for c in range(64):
            if ga[r][c] != gb[r][c]:
                changes.append((r, c, ga[r][c], gb[r][c]))
    print(f"idx {a} action={da.get('action')} kwargs={da.get('kwargs')} -> idx {b} action={db.get('action')} kwargs={db.get('kwargs')}")
    print(f"num changed cells: {len(changes)}")
    if changes:
        rs = [c[0] for c in changes]
        cs = [c[1] for c in changes]
        print(f"row range: {min(rs)}-{max(rs)}, col range: {min(cs)}-{max(cs)}")
        for ch in changes[:80]:
            print(ch)
        if len(changes) > 80:
            print(f"... and {len(changes)-80} more")
    print("levels_completed:", da["levels_completed"], "->", db["levels_completed"])
    print("action_count:", da["action_count"], "->", db["action_count"])
    print("available_actions:", da["available_actions"], "->", db["available_actions"])
    print("state:", da["state"], "->", db["state"])


if __name__ == "__main__":
    main()
