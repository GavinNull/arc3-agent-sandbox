"""Hypothesis interface and loader.

A hypothesis is a .py file in hypotheses/<game_id>/ exposing HYPOTHESIS,
an object satisfying the Hypothesis protocol below. Pure functions only.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Literal, Protocol, runtime_checkable

import numpy as np


@runtime_checkable
class Hypothesis(Protocol):
    id: str
    scope: Literal["full", "partial"]

    def mask(self, grid: np.ndarray) -> np.ndarray:
        """Boolean mask of cells the hypothesis claims to predict (partial scope)."""
        ...

    def step(self, grid: np.ndarray, action: str, params: dict | None) -> np.ndarray:
        """Pure function: predicted next grid for (grid, action, params)."""
        ...


def load_hypotheses(hyp_dir: Path) -> list:
    """Load all hypotheses from a directory, sorted by filename."""
    hyp_dir = Path(hyp_dir)
    out = []
    if not hyp_dir.is_dir():
        return out
    for py in sorted(hyp_dir.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"hyp_{py.stem}", py)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        hyp = getattr(mod, "HYPOTHESIS", None)
        if hyp is None:
            raise ValueError(f"{py} does not define HYPOTHESIS")
        out.append(hyp)
    return out


def load_hypothesis(hyp_dir: Path, hyp_id: str):
    for h in load_hypotheses(hyp_dir):
        if h.id == hyp_id:
            return h
    raise KeyError(f"hypothesis {hyp_id!r} not found in {hyp_dir}")
