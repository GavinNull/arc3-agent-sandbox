"""与一个回合制网格游戏交互的接口。

用法：
    import gridenv
    f = gridenv.reset()                    # 开局；再次调用为重置（重置计入动作数）
    f = gridenv.step("ACTION1")            # 简单动作：ACTION1..ACTION5
    f = gridenv.step("ACTION6", x=3, y=7)  # 点击动作：x=列, y=行, 取值 0..63

返回的 frame 对象字段（均为事实描述）：
    f.grids               本动作内的逐帧动画列表；每帧是 64x64 的二维列表
                          （grid[row][col]，单元格取值 0-15）；最后一帧是动作
                          结束后的当前状态
    f.state               "NOT_FINISHED" | "WIN" | "GAME_OVER"
    f.levels_completed    已完成的关卡数
    f.win_levels          通关所需关卡总数
    f.available_actions   当前可用动作编号列表（如 [1,2,3,4]）
    f.action_count        本关已消耗动作数（上限 1500，达到后 step 抛出异常）

gridenv.baseline() 返回每关的人类基准动作数列表。
reset()/step() 调用跨进程互斥；并发调用会阻塞等待，不会交错执行。
本模块其余部分是与游戏内容无关的胶水代码，不必阅读。
"""

from __future__ import annotations

import base64
import contextlib
import importlib
import json
import logging
import os
import time as _time
from dataclasses import dataclass, field
from pathlib import Path

os.environ.setdefault("OPERATION_MODE", "offline")

_L = logging.getLogger("gridenv.null")
_L.addHandler(logging.NullHandler())
_L.propagate = False

_pkg = importlib.import_module(base64.b64decode(b"YXJjX2FnaQ==").decode())
_eng = importlib.import_module(base64.b64decode(b"YXJjZW5naW5l").decode())
for _name in list(logging.Logger.manager.loggerDict):
    if _name.split(".")[0] in (_pkg.__name__, _eng.__name__):
        logging.getLogger(_name).disabled = True

_WORKSPACE = Path(__file__).resolve().parent
_ENVS = _WORKSPACE / "environment_files"
_LOG = _WORKSPACE / "runs" / "actions.jsonl"
_LOCK = _WORKSPACE / ".gridenv.lock"
_GAME = "game_J"
MAX_ACTIONS_PER_LEVEL = 1500
_STALE_LOCK_S = 120.0   # a lock older than this is a zombie: reclaim it
_LOCK_WAIT_S = 60.0     # total wait before giving up (never hang forever)


@contextlib.contextmanager
def _cross_process_lock():
    """Atomic O_EXCL lockfile, zero deps, cross-platform (no fcntl).

    Blocks concurrent reset()/step() across processes. Reclaims a lock whose
    file mtime is older than _STALE_LOCK_S (zombie from a crashed holder).
    Raises after _LOCK_WAIT_S of total waiting rather than hanging forever.
    """
    _LOCK.parent.mkdir(parents=True, exist_ok=True)
    fd = None
    waited = 0.0
    while fd is None:
        try:
            fd = os.open(str(_LOCK), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, ("%d %f" % (os.getpid(), _time.time())).encode())
        except FileExistsError:
            try:
                age = _time.time() - os.path.getmtime(_LOCK)
            except OSError:
                continue  # holder released between EEXIST and stat; retry
            if age > _STALE_LOCK_S:
                try:
                    os.remove(_LOCK)  # zombie lock: reclaim
                except OSError:
                    pass
                continue
            if waited >= _LOCK_WAIT_S:
                raise RuntimeError(
                    "gridenv lock held >%.0fs by another process" % _LOCK_WAIT_S)
            _time.sleep(0.05)
            waited += 0.05
    try:
        yield
    finally:
        if fd is not None:
            os.close(fd)
        with contextlib.suppress(OSError):
            os.remove(_LOCK)


@dataclass
class Frame:
    grids: list
    state: str
    levels_completed: int
    win_levels: int
    available_actions: list = field(default_factory=list)
    action_count: int = 0


_wrapper = None
_level_actions: dict = {}


def _convert(fd) -> Frame:
    if fd is None:
        raise RuntimeError("environment returned nothing")
    lvl = fd.levels_completed
    return Frame(
        grids=[g.tolist() if hasattr(g, "tolist") else g for g in fd.frame],
        state=fd.state.value if hasattr(fd.state, "value") else str(fd.state),
        levels_completed=lvl,
        win_levels=fd.win_levels,
        available_actions=list(fd.available_actions),
        action_count=_level_actions.get(lvl, 0),
    )


def _record(action: str, f: Frame) -> None:
    import time
    _LOG.parent.mkdir(exist_ok=True)
    with open(_LOG, "a", encoding="utf-8") as fh:
        json.dump({"action": action, "level": f.levels_completed,
                   "state": f.state, "ts": round(time.time(), 3)}, fh)
        fh.write("\n")


def reset() -> Frame:
    global _wrapper
    with _cross_process_lock():
        if _wrapper is None:
            arcade = _pkg.Arcade(operation_mode=_pkg.OperationMode.OFFLINE,
                                 environments_dir=str(_ENVS), logger=_L)
            _wrapper = arcade.make(_GAME)
            if _wrapper is None:
                raise RuntimeError("cannot open environment")
            f = _convert(_wrapper.observation_space)
            _record("OPEN", f)   # 开局重置不计费
            return f
        f = _convert(_wrapper.reset())
        _level_actions[f.levels_completed] = _level_actions.get(f.levels_completed, 0) + 1
        f.action_count = _level_actions[f.levels_completed]
        _record("RESET", f)
        return f


def step(action: str, x: int | None = None, y: int | None = None) -> Frame:
    with _cross_process_lock():
        if _wrapper is None:
            raise RuntimeError("call reset() first")
        ga = _eng.GameAction.from_name(action)
        cur = _convert(_wrapper.observation_space).levels_completed
        if _level_actions.get(cur, 0) >= MAX_ACTIONS_PER_LEVEL:
            raise RuntimeError(f"action cap reached for this level ({MAX_ACTIONS_PER_LEVEL})")
        data = {}
        if x is not None:
            data["x"] = x
        if y is not None:
            data["y"] = y
        fd = _wrapper.step(ga, data=data or None)
        _level_actions[cur] = _level_actions.get(cur, 0) + 1
        f = _convert(fd)
        _record(action, f)
        return f


def baseline() -> list:
    for meta in _ENVS.rglob("metadata.json"):
        data = json.loads(meta.read_text(encoding="utf-8"))
        if data.get("game_id", "").startswith(_GAME):
            return data.get("baseline_actions", [])
    return []
