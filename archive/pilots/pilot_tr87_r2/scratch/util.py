import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(*args):
    r = subprocess.run([sys.executable, str(ROOT/'bridge'/'play.py'), *args],
                       encoding='utf-8', capture_output=True)
    return r.stdout + r.stderr

def frame():
    run('frame', '--to', str(ROOT/'scratch'/'cur.txt'))
    g = json.loads((ROOT/'scratch'/'cur.txt').read_text())
    if isinstance(g[0][0], list):
        g = g[0]
    return g

def glyph(g, r0, c0, ink=5, h=5, w=5):
    return tuple(tuple(1 if g[r0+i][c0+j] == ink else 0 for j in range(w)) for i in range(h))

def show(p):
    return '\n'.join(''.join('#' if v else '.' for v in r) for r in p)

def cursor_slot(g, row=48):
    for c in range(64):
        if g[row][c] == 0:
            return (c - 15) // 7
    return None
