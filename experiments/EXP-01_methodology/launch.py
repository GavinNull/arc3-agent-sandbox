"""EXP-01 被试启动器：对每个未跑过的工作区起一个独立 headless agent 进程。

固定 prompt（四条件字面相同），200 turns / 2h 预算，并发 3。
实验者会话不介入被试运行；本脚本只做进程管理。
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EXP = Path(__file__).resolve().parent
RUNS = EXP / "runs"

PROMPT = "阅读本目录的 CLAUDE.md，按其中说明玩这个游戏，目标是通关。"
MAX_TURNS = "200"
TIMEOUT_S = 7200
PARALLEL = 3

CLAUDE = shutil.which("claude")


def run_one(ws: Path) -> dict:
    meta_path = ws / "runs" / "agent_meta.json"
    if meta_path.exists():
        return {"run": ws.name, "skipped": True}
    runs_dir = ws / "runs"
    stray = sorted(p.name for p in runs_dir.iterdir()) if runs_dir.exists() else []
    if stray:
        print(f"[refuse] {ws.name}: runs/ already contains {stray} but no "
              f"agent_meta.json — workspace is not fresh (reused/rerun?). "
              f"Delete and rebuild with build_workspace.py before launching.",
              flush=True)
        return {"run": ws.name, "skipped": True, "reason": "not_fresh", "stray": stray}
    t0 = time.time()
    try:
        proc = subprocess.run(
            [CLAUDE, "-p", PROMPT, "--max-turns", MAX_TURNS, "--model", "claude-sonnet-5"],
            cwd=str(ws), encoding="utf-8", capture_output=True,
            timeout=TIMEOUT_S, shell=False)
        rc, timed_out = proc.returncode, False
        stdout, stderr = proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as e:
        rc, timed_out = None, True
        stdout = e.stdout or ""
        stderr = e.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")
    meta = {"run": ws.name, "prompt": PROMPT, "max_turns": int(MAX_TURNS),
            "timeout_s": TIMEOUT_S, "returncode": rc, "timed_out": timed_out,
            "wall_s": round(time.time() - t0, 1)}
    (ws / "runs").mkdir(exist_ok=True)
    (ws / "runs" / "agent_stdout.txt").write_text(stdout or "", encoding="utf-8")
    (ws / "runs" / "agent_stderr.txt").write_text(stderr or "", encoding="utf-8")
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False),
                         encoding="utf-8")
    print(f"[done] {ws.name} rc={rc} timed_out={timed_out} wall={meta['wall_s']}s",
          flush=True)
    return meta


def main() -> None:
    if not CLAUDE:
        raise SystemExit("claude CLI not found on PATH")
    targets = [d for d in sorted(RUNS.iterdir())
               if d.is_dir() and not d.name.startswith("dryrun")]
    print(f"launching {len(targets)} runs, parallel={PARALLEL}", flush=True)
    with ThreadPoolExecutor(max_workers=PARALLEL) as ex:
        results = list(ex.map(run_one, targets))
    print(json.dumps(results, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
