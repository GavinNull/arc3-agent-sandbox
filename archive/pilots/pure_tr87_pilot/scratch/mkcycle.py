import json
from pathlib import Path
from solver import canon

raw = """
#####/.#..#/.#..#/.####/....#
..#../#####/#.#.#/#####/..#..
####./#..##/#...#/##..#/.####
..#../#####/#...#/#...#/#####
#####/#...#/#####/.#.#./.###.
..###/..#.#/#####/#.#../###..
#####/#.#.#/#.###/#...#/#####
""".split()
cyc = []
for spec in raw:
    bm = tuple(tuple(1 if ch == "#" else 0 for ch in row) for row in spec.split("/"))
    cyc.append(canon(bm))
assert len(set(cyc)) == 7, "canon collision!"
Path(__file__).with_name("cycle.json").write_text(json.dumps([[list(r) for r in g] for g in cyc]))
print("ok")
