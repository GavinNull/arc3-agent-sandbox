"""Adapter interface: the only place allowed to touch the arc-agi SDK / network.

Adapters absorb SDK differences so the play.py CLI contract stays fixed.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import numpy as np

# Actions accepted by the CLI. ACTION6 is the click action (x=col, y=row).
SIMPLE_ACTIONS = ["ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5", "ACTION7"]
CLICK_ACTION = "ACTION6"
ALL_ACTIONS = SIMPLE_ACTIONS[:5] + [CLICK_ACTION]


@dataclass
class StepResult:
    """Backend-agnostic result of one environment action."""
    grid: np.ndarray  # final 2D grid after the action
    state: str  # NOT_PLAYED / NOT_FINISHED / WIN / GAME_OVER
    levels_completed: int
    win_levels: int
    available_actions: list = field(default_factory=list)
    full_reset: bool = False
    raw_frames: list = field(default_factory=list)  # all animation grids (ndarrays)


class Adapter(ABC):
    """One adapter instance = one open environment session."""

    @abstractmethod
    def open(self, game_id: str) -> StepResult:
        """Open/reset the environment; returns the initial frame."""

    @abstractmethod
    def act(self, action: str, params: dict | None = None) -> StepResult:
        """Perform one action. action in ALL_ACTIONS or 'RESET'."""

    @abstractmethod
    def baseline_actions(self) -> list | None:
        """Per-level human baseline action counts, or None if unknown."""

    def scorecard_info(self) -> dict:
        return {"backend": type(self).__name__, "scorecard": None}

    def close(self) -> None:
        pass
