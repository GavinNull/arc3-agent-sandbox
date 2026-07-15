import gridenv

def pgrid(g):
    for row in g:
        print(''.join(str(c) if c else '.' for c in row))

f = gridenv.reset()
print("nframes", len(f.grids))
f = gridenv.step("ACTION6", x=15, y=12)  # click inside a '2' pattern cell area (top-left grid, row10-15,col10-15 dotted area)
print("nframes", len(f.grids), "avail", f.available_actions)
for i,g in enumerate(f.grids):
    print("frame", i)
    pgrid(g)
