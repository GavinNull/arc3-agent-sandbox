"""Send one command to the running server.py and wait for its matching result.

Usage:
    python scratch/client.py RESET
    python scratch/client.py ACTION1
    python scratch/client.py ACTION6 3 7
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.jsonl"
RESULT = HERE / "result.jsonl"

CHARS = " .:-=+*#%@&$0123456789ABCDEF"


def render(grid):
    return "\n".join("".join(CHARS[v] if v < len(CHARS) else "?" for v in row) for row in grid)


def next_id():
    if not CMD.exists() or not CMD.read_text(encoding="utf-8").strip():
        return 1
    lines = CMD.read_text(encoding="utf-8").strip().split("\n")
    return json.loads(lines[-1])["id"] + 1


def main():
    action = sys.argv[1]
    x = int(sys.argv[2]) if len(sys.argv) > 2 else None
    y = int(sys.argv[3]) if len(sys.argv) > 3 else None
    cid = next_id()
    cmd = {"id": cid, "action": action, "x": x, "y": y}
    with open(CMD, "a", encoding="utf-8") as fh:
        json.dump(cmd, fh)
        fh.write("\n")

    deadline = time.time() + 30
    while time.time() < deadline:
        if RESULT.exists():
            for line in RESULT.read_text(encoding="utf-8").strip().split("\n"):
                if not line:
                    continue
                obj = json.loads(line)
                if obj.get("id") == cid:
                    if not obj.get("ok"):
                        print("ERROR:", obj.get("error"))
                        return
                    print("action:", cmd["action"], x, y)
                    print("state:", obj["state"], "levels_completed:", obj["levels_completed"],
                          "win_levels:", obj["win_levels"])
                    print("available_actions:", obj["available_actions"], "action_count:", obj["action_count"])
                    print("grid_summary:", obj["grid_summary"])
                    print(render(obj["last_grid"]))
                    return
        time.sleep(0.1)
    print("TIMEOUT waiting for result")


if __name__ == "__main__":
    main()
