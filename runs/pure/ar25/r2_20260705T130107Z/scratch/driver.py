"""Persistent driver: polls cmd/*.json, executes actions, writes out/*.json."""
import json, time, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import gridenv

WS = Path(__file__).parent
CMD = WS / "cmd"
OUT = WS / "out"
CMD.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

f = gridenv.reset()
print("opened", f.state, f.levels_completed, "/", f.win_levels, f.available_actions, flush=True)
print("baseline", gridenv.baseline(), flush=True)

def render(g):
    return ["".join("%x" % c for c in row) for row in g]

def summarize(fr, nframes):
    return {
        "state": fr.state, "levels": fr.levels_completed, "win_levels": fr.win_levels,
        "avail": fr.available_actions, "count": fr.action_count, "nframes": nframes,
        "grid": render(fr.grids[-1]),
    }

seen = set()
while True:
    for p in sorted(q for q in CMD.glob("*.json") if q.name not in seen):
        seen.add(p.name)
        try:
            spec = json.loads(p.read_text(encoding="utf-8"))
            results = []
            for c in spec["cmds"]:
                if c[0] == "LOOK":
                    fr = f  # last frame we saw (updated below)
                elif c[0] == "RESET":
                    fr = gridenv.reset()
                elif c[0] == "QUIT":
                    (OUT / p.name).write_text(json.dumps({"quit": True}), encoding="utf-8")
                    sys.exit(0)
                else:
                    kw = {"x": c[1], "y": c[2]} if len(c) >= 3 else {}
                    fr = gridenv.step(c[0], **kw)
                f = fr
                results.append(summarize(fr, len(fr.grids)))
            out = {"ok": True, "results": results}
        except Exception as e:
            out = {"ok": False, "error": repr(e)}
        (OUT / p.name).write_text(json.dumps(out), encoding="utf-8")
        print("done", p.name, flush=True)
    time.sleep(0.2)
