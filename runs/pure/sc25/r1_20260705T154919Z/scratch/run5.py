import gridenv

f = gridenv.reset()
print('reset', f.state, f.action_count)
for i in range(70):
    f = gridenv.step("ACTION1")
    if i % 10 == 0 or f.state != 'NOT_FINISHED':
        g = f.grids[-1]
        bar_full = sum(1 for r in range(64) if g[r][62]==14)
        print(i, 'ac', f.action_count, 'state', f.state, 'bar_full_rows', bar_full)
    if f.state != 'NOT_FINISHED':
        break
print('final ac', f.action_count, 'state', f.state)
