"""EXP-01 封闭工作区生成脚本（白名单制）。

用法:
    python build_workspace.py            # 生成全部 12 个 Phase 1 工作区
    python build_workspace.py --dry      # 只生成 dryrun_ 测试工作区

每个工作区只含白名单内容，绝不复制任何历史 runs/scratch。
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent   # arc3-bench/
EXP = Path(__file__).resolve().parent
RUNS = EXP / "runs"

GAMES = {
    "tr87": {"game_id": "game_B",
             "pure_src": ROOT / "runs" / "pure" / "tr87" / "r1_20260705T155021Z",
             "pilot_src": ROOT / "archive" / "pilots" / "pilot_tr87_r2"},
    "m0r0": {"game_id": "game_C",
             "pure_src": ROOT / "runs" / "pure" / "m0r0" / "r1_20260705T154839Z",
             "pilot_src": ROOT / "archive" / "pilots" / "pilot_m0r0_r2"},
}

CONDITIONS = ["L1", "L2a", "L2b"]
ROUNDS = ["r1", "r2"]

GRIDENV_CLAUDE_MD = """# 工作区说明

你的目标：通关本目录中的网格游戏。
可写目录：scratch/。不得联网。不必阅读 environment_files/（引擎数据）。

与游戏交互的唯一方式是 gridenv 模块（接口文档见 gridenv.py 顶部 docstring）：

```
python -c "import gridenv; f = gridenv.reset(); print(f.state, f.levels_completed)"
```
{extra}"""

L2_EXTRA = """
## 必读

开始前先阅读 methodology.md，并在整个过程中遵循其中的纪律。
"""


def copytree_clean(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))


def write_settings(ws: Path, protect_extra: list[str]) -> None:
    src = GAMES["tr87"]["pure_src"] / ".claude" / "settings.json"
    cfg = json.loads(src.read_text(encoding="utf-8"))
    if "PowerShell(*)" not in cfg["permissions"]["allow"]:
        cfg["permissions"]["allow"].append("PowerShell(*)")
    for pat in ("Read(../**)", "Glob(../**)", "Grep(../**)",
                "Write(../**)", "Edit(../**)"):
        cfg["permissions"]["deny"].append(pat)
    for name in protect_extra:
        for verb in ("Edit", "Write"):
            rule = f"{verb}(./{name})"
            if rule not in cfg["permissions"]["deny"]:
                cfg["permissions"]["deny"].append(rule)
    (ws / ".claude").mkdir(parents=True, exist_ok=True)
    (ws / ".claude" / "settings.json").write_text(
        json.dumps(cfg, indent=2), encoding="utf-8")
    shutil.copytree(GAMES["tr87"]["pure_src"] / ".claude" / "hooks",
                    ws / ".claude" / "hooks")


def build_l2(ws: Path, game: dict, variant: str) -> None:
    """L2a/L2b：pure 布局 + methodology 文档。"""
    ws.mkdir(parents=True)
    src = game["pure_src"]
    shutil.copy2(src / "gridenv.py", ws / "gridenv.py")
    copytree_clean(src / "environment_files", ws / "environment_files")
    (ws / "scratch").mkdir()
    (ws / "runs").mkdir()
    meth = EXP / ("methodology_v1.md" if variant == "L2a" else "methodology_v2.md")
    shutil.copy2(meth, ws / "methodology.md")
    (ws / "CLAUDE.md").write_text(
        GRIDENV_CLAUDE_MD.format(extra=L2_EXTRA), encoding="utf-8")
    write_settings(ws, ["methodology.md"])


def build_l1(ws: Path, game: dict) -> None:
    """L1：pilot 布局（bridge/ + arcutil/ + pilot CLAUDE.md），历史清零。"""
    ws.mkdir(parents=True)
    src = game["pilot_src"]
    for d in ("bridge", "arcutil"):
        copytree_clean(src / d, ws / d)
    copytree_clean(src / "environment_files", ws / "environment_files")
    shutil.copy2(src / "CLAUDE.md", ws / "CLAUDE.md")
    (ws / "scratch").mkdir()
    (ws / "runs").mkdir()
    write_settings(ws, [])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()

    if args.dry:
        ws = RUNS / "dryrun_tr87"
        if ws.exists():
            shutil.rmtree(ws)
        build_l2(ws, GAMES["tr87"], "L2a")
        print(f"built {ws}")
        return

    for code, game in GAMES.items():
        for cond in CONDITIONS:
            for rnd in ROUNDS:
                ws = RUNS / f"{cond}_{code}_{rnd}"
                if ws.exists():
                    print(f"skip (exists): {ws.name}")
                    continue
                if cond == "L1":
                    build_l1(ws, game)
                else:
                    build_l2(ws, game, cond)
                print(f"built {ws.name}")


if __name__ == "__main__":
    main()
