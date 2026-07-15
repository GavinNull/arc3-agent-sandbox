import json
import sys
from pathlib import Path

CHARS = " .:-=+*#%@&$0123456789ABCDEF"


def render(grid):
    lines = []
    for row in grid:
        lines.append("".join(CHARS[v] if v < len(CHARS) else "?" for v in row))
    return "\n".join(lines)


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "history.jsonl"
    idx = int(sys.argv[2]) if len(sys.argv) > 2 else -1
    lines = path.read_text(encoding="utf-8").strip().split("\n")
    entry = json.loads(lines[idx])
    print("action:", entry.get("action"), "state:", entry.get("state"), "levels:", entry.get("levels_completed"))
    print(render(entry["last_grid"]))
