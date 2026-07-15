"""Minimal offline arc_agi facade for loading the bundled game source."""
import importlib.util, json
from pathlib import Path
from types import SimpleNamespace

class OperationMode: OFFLINE='offline'; NORMAL='normal'
class _State:
    def __init__(self,v): self.value=v
class _Frame:
    def __init__(self,game):
        done=game._current_level_index >= len(game._levels)
        self.frame=[game.render()]; self.state=_State('WIN' if done else ('GAME_OVER' if game._lost else 'NOT_FINISHED'))
        self.levels_completed=min(game._current_level_index,len(game._levels)); self.win_levels=len(game._levels)
        self.available_actions=['ACTION1','ACTION2','ACTION3','ACTION4']; self.full_reset=False
class _Env:
    def __init__(self,game,baseline): self.game=game; self.info=SimpleNamespace(baseline_actions=baseline); self.observation_space=_Frame(game)
    def reset(self): return self.observation_space
    def step(self,action,data=None):
        self.game.action=action; self.game._complete=False
        for _ in range(10000):
            self.game.step()
            if self.game._complete: break
        if not self.game._complete: raise RuntimeError('action did not complete')
        self.observation_space=_Frame(self.game); return self.observation_space
class Arcade:
    def __init__(self,operation_mode,environments_dir,logger=None): self.root=Path(environments_dir)
    def make(self,game_id,seed=0):
        src=self.root/game_id/'v1'/'gameb.py'; meta=self.root/game_id/'v1'/'metadata.json'
        if not src.exists(): return None
        spec=importlib.util.spec_from_file_location('_gameb_local',src); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        baseline=json.loads(meta.read_text(encoding='utf-8')).get('baseline_actions')
        return _Env(mod.GameB(),baseline)
