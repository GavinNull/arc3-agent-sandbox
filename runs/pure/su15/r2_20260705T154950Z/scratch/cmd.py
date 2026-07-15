f = gridenv._convert(gridenv._wrapper.observation_space)
print('state', f.state, 'levels_completed', f.levels_completed, 'win_levels', f.win_levels, 'grids len', len(f.grids))
