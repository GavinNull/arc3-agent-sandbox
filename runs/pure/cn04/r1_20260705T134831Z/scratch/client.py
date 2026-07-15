"""Client for serve.py. Usage:
  python client.py reset | baseline | step ACTION1 | step ACTION6 3 7
  python client.py ops '[{"op":...}]'
Flags: --grid to print full grid.
"""
import json
import sys
import time
from pathlib import Path

SC = Path(__file__).resolve().parent
CMD = SC / "cmd.json"
OUT = SC / "out.json"


def send(ops, timeout=180):
    cid = int(time.time() * 1000)
    CMD.write_text(json.dumps({"id": cid, "ops": ops}), encoding="utf-8")
    t0 = time.time()
    while time.time() - t0 < timeout:
        if OUT.exists():
            try:
                out = json.loads(OUT.read_text(encoding="utf-8"))
            except Exception:
                time.sleep(0.05)
                continue
            if out.get("id") == cid:
                return out
        time.sleep(0.05)
    raise SystemExit("timeout waiting for server")


def main():
    args = list(sys.argv[1:])
    show_grid = "--grid" in args
    if show_grid:
        args.remove("--grid")
    if args[0] == "ops":
        ops = json.loads(args[1])
    elif args[0] == "reset":
        ops = [{"op": "reset"}]
    elif args[0] == "baseline":
        ops = [{"op": "baseline"}]
    elif args[0] == "step":
        op = {"op": "step", "action": args[1]}
        if len(args) > 2:
            op["x"] = int(args[2])
            op["y"] = int(args[3])
        ops = [op]
    else:
        raise SystemExit("unknown command")
    out = send(ops)
    for r in out["results"]:
        if "grid" in r:
            g = r.pop("grid")
            print(json.dumps(r))
            if show_grid:
                print("\n".join(g))
        else:
            print(json.dumps(r))


if __name__ == "__main__":
    main()
