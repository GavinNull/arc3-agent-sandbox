"""Send one command to the running server.py and print/save the response."""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CMD = HERE / "cmd.json"
RESP = HERE / "resp.json"
IDFILE = HERE / "cmd_id.txt"


def next_id():
    n = int(IDFILE.read_text()) + 1 if IDFILE.exists() else 0
    IDFILE.write_text(str(n))
    return n


def send(op, action=None, x=None, y=None, timeout=30):
    cid = next_id()
    cmd = {"id": cid, "op": op, "action": action, "x": x, "y": y}
    CMD.write_text(json.dumps(cmd), encoding="utf-8")
    start = time.time()
    while time.time() - start < timeout:
        if RESP.exists():
            try:
                resp = json.loads(RESP.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                time.sleep(0.05)
                continue
            if resp.get("id") == cid:
                return resp
        time.sleep(0.05)
    raise TimeoutError("no response from server")


if __name__ == "__main__":
    op = sys.argv[1]
    action = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != "-" else None
    x = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != "-" else None
    y = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4] != "-" else None
    resp = send(op, action, x, y)
    grid = resp.pop("grid", None)
    print(json.dumps(resp, indent=2))
    if grid is not None:
        with open(HERE / "last_grid.txt", "w", encoding="utf-8") as fh:
            for row in grid:
                fh.write(" ".join("%2d" % v for v in row) + "\n")
