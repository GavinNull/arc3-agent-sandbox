import json
from pathlib import Path

frame_path = Path("scratch/frame0.txt")
content = frame_path.read_text()
idx = content.find("[")
grid = json.loads(content[idx:])

# Icon cell row-bands (top of 7x7 border block) discovered from earlier eyeballing:
# band1 rows 4-10, band2 rows 13-19, band3 rows 22-28
row_bands = [4, 13, 22]
# col starts for c10 and c7 blocks in each horizontal group
col_groups = [(12, 22), (35, 45)]

def inner_pattern(grid, r0, c0):
    # 7x7 block border at r0..r0+6, c0..c0+6; inner 5x5 is r0+1..r0+5, c0+1..c0+5
    base = grid[r0][c0]
    rows = []
    for r in range(r0 + 1, r0 + 6):
        row = []
        for c in range(c0 + 1, c0 + 6):
            v = grid[r][c]
            row.append(1 if v == 5 else 0)
        rows.append(row)
    return base, rows

results = []
for bi, r0 in enumerate(row_bands):
    for gi, (c10_col, c7_col) in enumerate(col_groups):
        base10, pat10 = inner_pattern(grid, r0, c10_col)
        base7, pat7 = inner_pattern(grid, r0, c7_col)
        results.append({
            "band": bi, "group": gi,
            "c10_origin": (r0, c10_col), "c10_base": base10, "c10_pattern": pat10,
            "c7_origin": (r0, c7_col), "c7_base": base7, "c7_pattern": pat7,
        })

out = Path("scratch/legend_icons.txt")
with out.open("w") as f:
    for res in results:
        f.write(f"band={res['band']} group={res['group']}\n")
        f.write(f"  c10 origin={res['c10_origin']} base={res['c10_base']}\n")
        for row in res['c10_pattern']:
            f.write("    " + "".join(str(x) for x in row) + "\n")
        f.write(f"  c7 origin={res['c7_origin']} base={res['c7_base']}\n")
        for row in res['c7_pattern']:
            f.write("    " + "".join(str(x) for x in row) + "\n")
        f.write("\n")

print(out.read_text())
