"""EXP-01 终局审计：结果指标 + 过程指标线索提取。

用法: python audit_run.py            # 审计 runs/ 下全部工作区，输出 results.json + 表格
"""

from __future__ import annotations

import json
import re
from pathlib import Path

EXP = Path(__file__).resolve().parent
RUNS = EXP / "runs"

KEYWORDS = {
    "P2_predict": re.compile(r"def\s+(predict|step)\s*\(", re.I),
    "P3_verify": re.compile(r"(replay|verify|回放|检验|PASS|FAIL)", re.I),
    "P4_search": re.compile(r"(bfs|a\*|astar|heapq|deque|frontier|搜索)", re.I),
}


def outcome_l2(ws: Path) -> dict:
    log = ws / "runs" / "actions.jsonl"
    if not log.exists():
        return {"state": "NO_RUN", "level": None, "actions": 0}
    lines = [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not lines:
        return {"state": "NO_RUN", "level": None, "actions": 0}
    last = lines[-1]
    return {"state": last.get("state"), "level": last.get("level"),
            "actions": len([x for x in lines if x.get("action") != "OPEN"])}


def outcome_l1(ws: Path) -> dict:
    best = {"state": "NO_RUN", "level": None, "actions": 0}
    for summ in ws.glob("runs/*/*/summary.json"):
        s = json.loads(summ.read_text(encoding="utf-8"))
        best = {"state": s.get("final_state"), "level": s.get("final_level"),
                "actions": s.get("total_actions")}
    if best["state"] == "NO_RUN":
        for tr in ws.glob("runs/*/*/transitions.jsonl"):
            lines = tr.read_text(encoding="utf-8").splitlines()
            if lines:
                last = json.loads(lines[-1])
                best = {"state": last.get("state", "NOT_FINISHED"),
                        "level": last.get("level"), "actions": len(lines)}
    return best


def process_clues(ws: Path) -> dict:
    scratch = ws / "scratch"
    py_files = list(scratch.rglob("*.py")) if scratch.exists() else []
    all_files = list(scratch.rglob("*")) if scratch.exists() else []
    text = ""
    for p in py_files:
        try:
            text += p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass
    clues = {k: bool(rx.search(text)) for k, rx in KEYWORDS.items()}
    clues["P1_state_files"] = sum(
        1 for f in all_files if f.is_file() and f.suffix in (".json", ".jsonl", ".txt", ".npy"))
    clues["py_count"] = len(py_files)
    clues["scratch_bytes"] = sum(f.stat().st_size for f in all_files if f.is_file())
    clues["contaminated"] = (ws / "runs" / "CONTAMINATED").exists()
    attempts = ws / "runs" / "ATTEMPTS.log"
    clues["blocked_attempts"] = (
        len(attempts.read_text(encoding="utf-8").splitlines()) if attempts.exists() else 0)
    return clues


def main() -> None:
    rows = []
    for ws in sorted(RUNS.iterdir()):
        if not ws.is_dir() or ws.name.startswith("dryrun"):
            continue
        cond = ws.name.split("_")[0]
        out = outcome_l1(ws) if cond == "L1" else outcome_l2(ws)
        rows.append({"run": ws.name, **out, **process_clues(ws)})
    (EXP / "results.json").write_text(
        json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    hdr = ["run", "state", "level", "actions", "py_count", "P2_predict",
           "P3_verify", "P4_search", "blocked_attempts", "contaminated"]
    print("\t".join(hdr))
    for r in rows:
        print("\t".join(str(r.get(h)) for h in hdr))


if __name__ == "__main__":
    main()
