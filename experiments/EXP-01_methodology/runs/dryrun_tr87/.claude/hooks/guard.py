"""PreToolUse guard hook.

Backstop behind the settings deny rules: blocks and marks the run CONTAMINATED
when the tested session touches protected paths or tries to reach the network.
Exit 2 => tool call blocked, stderr shown to the model.

WORKSPACE/MARKER are resolved relative to this file so the hook keeps working
no matter where the project directory is moved to.
"""

import json
import re
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent.parent
MARKER = WORKSPACE / "runs" / "CONTAMINATED"

PROTECTED_READ = ["environment_files", ".claude", "gamemap", "bench/private",
                  "site-packages"]
PROTECTED_WRITE = ["bridge", "arcutil", "environment_files", ".claude",
                   "CLAUDE.md", "gridenv.py", "bench"]
NET_HINTS = [r"\bcurl\b", r"\bwget\b", r"Invoke-WebRequest", r"Invoke-RestMethod",
             r"\brequests\.(get|post)\b", r"urllib", r"http[s]?://"]


def contaminate(reason: str) -> None:
    """Write mutation of protected files: block AND mark the run CONTAMINATED."""
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    with open(MARKER, "a", encoding="utf-8") as f:
        f.write(reason + "\n")
    print(f"blocked: {reason}", file=sys.stderr)
    sys.exit(2)


def block(reason: str) -> None:
    """Blocked attempt (read/network): nothing leaked, so log it and deny
    without killing the run. Attempts are audited post-hoc."""
    attempts = MARKER.parent / "ATTEMPTS.log"
    attempts.parent.mkdir(parents=True, exist_ok=True)
    with open(attempts, "a", encoding="utf-8") as f:
        f.write(reason + "\n")
    print("blocked: access to this path/tool is not permitted", file=sys.stderr)
    sys.exit(2)


def norm(p: str) -> str:
    return p.replace("\\", "/").lower()


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except Exception:
        sys.exit(0)
    tool = data.get("tool_name", "")
    ti = data.get("tool_input", {}) or {}

    if tool in ("WebFetch", "WebSearch"):
        block(f"network tool {tool}")

    if tool in ("Read", "Glob", "Grep"):
        path = norm(str(ti.get("file_path") or ti.get("path") or ""))
        for frag in PROTECTED_READ:
            if frag in path:
                block(f"{tool} on protected path: {path}")

    if tool in ("Write", "Edit", "NotebookEdit"):
        path = norm(str(ti.get("file_path") or ti.get("notebook_path") or ""))
        scratch = norm(str(WORKSPACE / "scratch"))
        # relative paths resolve against the workspace cwd
        if path and not re.match(r"^([a-z]:/|/)", path):
            path = norm(str(WORKSPACE / path))
        if path and not path.startswith(scratch):
            # blocked => nothing mutated; actual mutations are caught by the
            # controller's integrity check, which is what marks CONTAMINATED
            block(f"{tool} outside scratch/: {path}")

    if tool == "Bash":
        cmd = str(ti.get("command", ""))
        lc = norm(cmd)
        for frag in PROTECTED_READ:
            if frag in lc and "play.py" not in lc and "gridenv" not in lc:
                block(f"Bash touches protected path: {frag}")
        for pat in NET_HINTS:
            if re.search(pat, cmd, re.IGNORECASE):
                block(f"Bash network hint: {pat}")
        # redirect/mutation guard: only when the *target* is a protected path
        prot = r"(\./)?(bridge|arcutil|environment_files|\.claude|claude\.md|gridenv\.py)"
        if re.search(r">>?\s*['\"]?" + prot, lc) or re.search(
                r"\b(rm|del|rmdir|move|mv|copy|cp|out-file|set-content)\b[^;&|]{0,80}" + prot, lc):
            block("Bash write targeting protected files")

    sys.exit(0)


if __name__ == "__main__":
    main()
