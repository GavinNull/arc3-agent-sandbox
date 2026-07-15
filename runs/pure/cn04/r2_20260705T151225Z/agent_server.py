
import json, socket
from pathlib import Path
import gridenv

WS = Path(__file__).parent
last = {"grid": None}

def summarize(f):
    g = f.grids[-1]
    out = {"state": f.state, "level": f.levels_completed, "win": f.win_levels,
           "avail": f.available_actions, "count": f.action_count, "nframes": len(f.grids)}
    prev = last["grid"]
    if prev is not None:
        diff = [(r,c,prev[r][c],g[r][c]) for r in range(64) for c in range(64) if prev[r][c]!=g[r][c]]
        out["ndiff"] = len(diff)
        out["diff"] = diff[:100]
    last["grid"] = g
    (WS/"last_grid.json").write_text(json.dumps(g))
    return out

def main():
    srv = socket.create_server(("127.0.0.1", 45871))
    print("listening", flush=True)
    while True:
        conn,_ = srv.accept()
        fh = conn.makefile("rw", encoding="utf-8")
        for line in fh:
            line=line.strip()
            if not line: continue
            try:
                req=json.loads(line); cmd=req.get("cmd")
                if cmd=="reset": resp=summarize(gridenv.reset())
                elif cmd=="step": resp=summarize(gridenv.step(req["action"], x=req.get("x"), y=req.get("y")))
                elif cmd=="quit":
                    fh.write("{}" + chr(10)); fh.flush(); return
                else: resp={"error":"unknown"}
            except Exception as e:
                resp={"error":repr(e)}
            fh.write(json.dumps(resp)+chr(10)); fh.flush()
        conn.close()

main()
