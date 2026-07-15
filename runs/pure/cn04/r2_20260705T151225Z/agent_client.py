
import json, socket

def send(reqs):
    s = socket.create_connection(("127.0.0.1", 45871))
    fh = s.makefile("rw", encoding="utf-8")
    out = []
    for r in reqs:
        fh.write(json.dumps(r)+chr(10)); fh.flush()
        out.append(json.loads(fh.readline()))
    s.close()
    return out

def show_grid(path="last_grid.json"):
    g = json.load(open(path))
    chars = "0123456789abcdef"
    for r in range(64):
        print("".join(chars[v] for v in g[r]))
