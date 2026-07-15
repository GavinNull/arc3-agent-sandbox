"""把 runs/ 下每个被试工作区在 ~/.claude.json 里标记为已信任。

背景：headless (`claude -p`) 下 workspace-trust 对话框会被跳过，但跳过
不等于信任——未信任时 settings.json 里的 permissions.allow 会被整体忽略，
导致 Write(./scratch/**) 这类本该自动放行的操作在无 TTY 场景下卡住，
agent 只能在文本里请求批准然后放弃（这是 Phase 1 里 3 局早停的根因）。

不用 --dangerously-skip-permissions：验证过它会连 PreToolUse guard.py
hook 一起绕过，导致越权写入不受阻拦，不适合这个沙盒实验。
"""

from __future__ import annotations

import json
from pathlib import Path

CLAUDE_JSON = Path.home() / ".claude.json"
EXP = Path(__file__).resolve().parent
RUNS = EXP / "runs"


def main() -> None:
    data = json.loads(CLAUDE_JSON.read_text(encoding="utf-8"))
    projects = data.setdefault("projects", {})
    changed = []
    for ws in sorted(RUNS.iterdir()):
        if not ws.is_dir():
            continue
        key = str(ws.resolve()).replace("\\", "/")
        entry = projects.setdefault(key, {})
        if not entry.get("hasTrustDialogAccepted"):
            entry["hasTrustDialogAccepted"] = True
            changed.append(key)
    CLAUDE_JSON.write_text(json.dumps(data, indent=2, ensure_ascii=False),
                            encoding="utf-8")
    print(f"trusted {len(changed)} workspace(s):")
    for k in changed:
        print(f"  {k}")


if __name__ == "__main__":
    main()
