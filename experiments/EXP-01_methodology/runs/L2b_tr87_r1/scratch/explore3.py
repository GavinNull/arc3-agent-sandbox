import numpy as np
from pathlib import Path

g = np.load(str(Path(__file__).resolve().parent / "level1_entry_grid.npy"))

def box(r0,r1,c0,c1):
    return g[r0:r1+1, c0:c1+1]

legend_rows = [(4,10),(13,19),(22,28)]
legend_orange_cols = [[(5,11),(28,34)],[(5,11),(35,41)],[(5,11),(42,48)]]
legend_cyan_cols = [[(15,21),(38,58)],[(15,28),(45,58)],[(15,35),(52,58)]]

def split_units(c0,c1):
    width = c1-c0+1
    n = width//7
    return [(c0+7*i, c0+7*i+6) for i in range(n)]

legend_entries = []  # (orange_bitmap, [cyan_unit_bitmaps])
for i,(r0,r1) in enumerate(legend_rows):
    for j in range(2):
        oc0,oc1 = legend_orange_cols[i][j]
        cc0,cc1 = legend_cyan_cols[i][j]
        orange_bm = box(r0,r1,oc0,oc1)
        units = split_units(cc0,cc1)
        cyan_units = [box(r0,r1,u0,u1) for (u0,u1) in units]
        legend_entries.append((orange_bm, cyan_units, (r0,r1,oc0,oc1,cc0,cc1)))

print("num legend entries", len(legend_entries))
for idx,(ob,cus,meta) in enumerate(legend_entries):
    print(idx, "orange", meta[:4], "cyan units", len(cus), "cyan cols", meta[4:6])

# target glyphs: rows 40-46, cols 18-45, split into 4 units of 7
target_units = split_units(18,45)
target_bms = [box(40,46,u0,u1) for u0,u1 in target_units]
print("target units", target_units)

# candidate glyphs: rows 51-57, cols 7-55 split into 7 units of 7
cand_units = split_units(7,55)
cand_bms = [box(51,57,u0,u1) for u0,u1 in cand_units]
print("cand units", cand_units)

def eq(a,b):
    return a.shape==b.shape and np.array_equal(a,b)

# match target glyphs to legend orange glyphs
print("\n--- target -> legend orange match ---")
for ti, tb in enumerate(target_bms):
    matches = [li for li,(ob,cus,meta) in enumerate(legend_entries) if eq(ob,tb)]
    print("target", ti, "matches legend orange idx", matches)

print("\n--- legend cyan units -> candidate units match ---")
for li,(ob,cus,meta) in enumerate(legend_entries):
    for ui,cu in enumerate(cus):
        matches = [ci for ci,cb in enumerate(cand_bms) if eq(cu,cb)]
        print("legend", li, "cyan unit", ui, "matches candidate idx", matches)

np.save(str(Path(__file__).resolve().parent / "legend_orange0.npy"), legend_entries[0][0])
