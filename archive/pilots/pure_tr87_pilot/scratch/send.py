"""Send commands to server and print result. Usage: python send.py '<json cmds array>'"""
import json, sys, time, itertools
from pathlib import Path
SCR = Path(__file__).resolve().parent
CMD = SCR / "cmd.json"
RES = SCR / "res.json"
SEQ = SCR / "seq.txt"

def send(cmds, timeout=120):
    n = int(SEQ.read_text()) + 1 if SEQ.exists() else 1
    SEQ.write_text(str(n))
    CMD.write_text(json.dumps({"id": n, "cmds": cmds}))
    t0 = time.time()
    while time.time() - t0 < timeout:
        if RES.exists():
            try:
                r = json.loads(RES.read_text())
            except json.JSONDecodeError:
                time.sleep(0.1); continue
            if r.get("id") == n:
                return r["results"]
        time.sleep(0.15)
    raise TimeoutError("no response")

def pretty(results):
    for r in results:
        if "full" in r:
            full = r.pop("full")
            print(json.dumps(r))
            for i, line in enumerate(full):
                print(format(i, "02d"), line)
        else:
            print(json.dumps(r))

if __name__ == "__main__":
    pretty(send(json.loads(sys.argv[1])))
