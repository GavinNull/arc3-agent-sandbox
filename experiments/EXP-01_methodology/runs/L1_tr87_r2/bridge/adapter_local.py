"""Local-engine adapter.

State persistence model: each play.py invocation is a fresh process, so the
session is reconstructed by deterministic replay — reset the local game and
re-apply every action recorded in transitions.jsonl before applying the new
one. This relies on local-engine determinism (validated in
docs/env-semantics.md); the local engine runs headless at ~1000 FPS so replay
cost is negligible at Phase-0 scales.

First open may download game source via the ARC API (the one permitted
network use here); afterwards everything is offline.
"""

from __future__ import annotations

import logging
from pathlib import Path

from arc_agi import Arcade, OperationMode
from arcengine import GameAction

from .adapter_base import Adapter, StepResult

_NULL_LOGGER = logging.getLogger("arc3.null")
_NULL_LOGGER.addHandler(logging.NullHandler())
_NULL_LOGGER.propagate = False


def _to_step_result(fd) -> StepResult:
    if fd is None:
        raise RuntimeError("environment returned no frame data")
    frames = list(fd.frame)
    if not frames:
        raise RuntimeError(f"empty frame list (state={fd.state})")
    return StepResult(
        grid=frames[-1],
        state=fd.state.value if hasattr(fd.state, "value") else str(fd.state),
        levels_completed=fd.levels_completed,
        win_levels=fd.win_levels,
        available_actions=list(fd.available_actions),
        full_reset=bool(getattr(fd, "full_reset", False)),
        raw_frames=frames,
    )


class LocalAdapter(Adapter):
    def __init__(self, environments_dir: Path, seed: int = 0):
        self.environments_dir = Path(environments_dir)
        self.seed = seed
        self._env = None
        self._info = None

    def open(self, game_id: str) -> StepResult:
        # Try offline first; fall back to NORMAL (downloads via API) if absent.
        for mode in (OperationMode.OFFLINE, OperationMode.NORMAL):
            arcade = Arcade(
                operation_mode=mode,
                environments_dir=str(self.environments_dir),
                logger=_NULL_LOGGER,
            )
            env = arcade.make(game_id, seed=self.seed)
            if env is not None:
                self._env = env
                self._info = env.info
                fd = env.observation_space  # set by reset() during make()
                return _to_step_result(fd)
        raise RuntimeError(f"could not open game {game_id!r} (offline and download both failed)")

    def act(self, action: str, params: dict | None = None) -> StepResult:
        if self._env is None:
            raise RuntimeError("environment not open")
        if action == "RESET":
            return _to_step_result(self._env.reset())
        ga = GameAction.from_name(action)
        data = dict(params) if params else None
        return _to_step_result(self._env.step(ga, data=data))

    def replay(self, actions: list) -> StepResult | None:
        """Re-apply a recorded action list [(action, params), ...]."""
        last = None
        for action, params in actions:
            last = self.act(action, params)
        return last

    def baseline_actions(self) -> list | None:
        if self._info and self._info.baseline_actions:
            return list(self._info.baseline_actions)
        return None

    def scorecard_info(self) -> dict:
        return {"backend": "local", "scorecard": None,
                "note": "local runs are not scored; use api backend for scorecards"}
