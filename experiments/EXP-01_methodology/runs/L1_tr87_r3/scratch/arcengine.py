"""Minimal offline engine API sufficient for game_B."""
import copy
import numpy as np

class BlockingMode: BOUNDING_BOX = 1

class _Act:
    def __init__(self, ident): self.id=ident
class GameAction:
    ACTION1=1; ACTION2=2; ACTION3=3; ACTION4=4; ACTION5=5
    @classmethod
    def from_name(cls, name): return _Act(getattr(cls, name))

class Sprite:
    def __init__(self, pixels, name='', visible=True, collidable=False, tags=None, layer=0, **kw):
        self.pixels=[list(r) for r in pixels]; self.name=name; self.visible=visible
        self.collidable=collidable; self.tags=list(tags or []); self.layer=layer
        self.x=0; self.y=0; self.scale=1; self.rotation=0; self.blocking=None
    @property
    def width(self): return len(self.pixels[0]) * self.scale if self.pixels and self.pixels[0] else 0
    @property
    def height(self): return len(self.pixels) * self.scale
    def clone(self): return copy.deepcopy(self)
    def set_position(self,x,y): self.x=x; self.y=y; return self
    def set_scale(self,s): self.scale=s; return self
    def set_rotation(self,r): self.rotation=r%360; return self
    def set_blocking(self,b): self.blocking=b; return self
    def set_visible(self,v): self.visible=v; return self
    def color_remap(self,a,b):
        self.pixels=[[b if v==a else v for v in row] for row in self.pixels]; return self
    def rendered(self):
        p=[r[:] for r in self.pixels]
        for _ in range((self.rotation//90)%4): p=[list(r) for r in zip(*p[::-1])]
        if self.scale!=1: p=[[v for v in row for _ in range(self.scale)] for row in p for _ in range(self.scale)]
        return p

class Level:
    def __init__(self, sprites, grid_size=(64,64), data=None): self.sprites=sprites; self.grid_size=grid_size; self.data=data or {}
    def clone(self): return copy.deepcopy(self)
    def get_data(self,k): return self.data.get(k)
    def get_sprites_by_name(self,n): return [s for s in self.sprites if s.name==n]
    def get_sprites_by_tag(self,t): return [s for s in self.sprites if t in s.tags]
    def add_sprite(self,s): self.sprites.append(s)
    def remove_sprite(self,s):
        if s in self.sprites: self.sprites.remove(s)
    def get_sprite_at(self,x,y,kind=None):
        for s in reversed(sorted(self.sprites,key=lambda q:q.layer)):
            match = kind is None or s.name.startswith(kind) or kind in s.tags
            if match and s.x <= x < s.x+s.width and s.y <= y < s.y+s.height: return s
        return None

class Camera:
    def __init__(self, background=0, letter_box=0, interfaces=None): self.background=background; self.letter_box=letter_box; self.interfaces=interfaces or []
class RenderableUserDisplay: pass

class ARCBaseGame:
    def __init__(self,game_id,levels,camera,available_actions):
        self.game_id=game_id; self._clean_levels=[x.clone() for x in levels]; self._levels=[x.clone() for x in levels]
        self.camera=camera; self.available_actions=available_actions; self._current_level_index=0; self._complete=False; self._lost=False
        self.on_set_level(self.current_level)
    @property
    def current_level(self): return self._levels[self._current_level_index]
    def next_level(self):
        self._current_level_index += 1
        if self._current_level_index < len(self._levels): self.on_set_level(self.current_level)
    def complete_action(self): self._complete=True
    def lose(self): self._lost=True; self._complete=True
    def render(self):
        if self._current_level_index >= len(self._levels): return np.zeros((64,64),dtype=np.int16)
        lvl=self.current_level; h,w=lvl.grid_size; grid=np.ndarray([[self.camera.background]*w for _ in range(h)])
        for s in sorted(lvl.sprites,key=lambda q:q.layer):
            if not s.visible: continue
            for dy,row in enumerate(s.rendered()):
                for dx,v in enumerate(row):
                    yy=s.y+dy; xx=s.x+dx
                    if 0<=yy<h and 0<=xx<w and v>=0: grid[yy,xx]=v
        for itf in self.camera.interfaces: grid=itf.render_interface(grid)
        return grid
