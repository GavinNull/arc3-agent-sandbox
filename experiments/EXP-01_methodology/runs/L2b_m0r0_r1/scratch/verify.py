"""用 scratch/log.jsonl 全部历史回放校验 model.predict。

log.jsonl 每行含 before_hash/after_hash（可能为 null，表示这是 RESET 后第一步）和 action。
我们用 states/<hash>.json 取回完整 grid，用 model.state_from_grid 转成方块坐标，
再用 model.predict 对比。

注意：RESET/OPEN 动作不满足 predict 语义（它们是重置，不是方块移动），跳过校验，
只在 RESET 后重新以 after_grid 建立基准。
"""
from __future__ import annotations
import json
from pathlib import Path
import sys

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
import model  # noqa: E402

_STATES = _HERE / "states"
_LOG = _HERE / "log.jsonl"


def load_grid(h):
    return json.loads((_STATES / f"{h}.json").read_text(encoding="utf-8"))


def main():
    lines = [json.loads(l) for l in open(_LOG, encoding="utf-8") if l.strip()]
    n_checked = 0
    n_fail = 0
    for entry in lines:
        action = entry["action"]
        if action in ("RESET", "OPEN"):
            continue
        bh = entry.get("before_hash")
        ah = entry.get("after_hash")
        if bh is None or ah is None:
            continue
        before_grid = load_grid(bh)
        after_grid = load_grid(ah)
        before_state = model.state_from_grid(before_grid)
        pred = model.predict(before_state, action)
        actual = model.state_from_grid(after_grid)
        n_checked += 1
        if pred != actual:
            n_fail += 1
            print(f"FAIL i={entry.get('i')} action={action} before={before_state} "
                  f"pred={pred} actual={actual}")
    print(f"checked={n_checked} fail={n_fail}")
    if n_fail == 0:
        print("ALL PASS")
    else:
        print("SOME FAILED")


if __name__ == "__main__":
    main()
