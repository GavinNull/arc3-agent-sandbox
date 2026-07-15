import gridenv

def show(grid, label=""):
    print("---", label)
    palette = "0123456789ABCDEF"
    for row in grid:
        print("".join(palette[c] for c in row))

f = gridenv.reset()
show(f.grids[-1], "reset")
print(f.state, f.levels_completed, f.win_levels, f.available_actions, f.action_count)
