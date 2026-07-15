"""Graph search over a hypothesis's step() function. Pure infrastructure.

Goal predicates are supplied by the caller (Phase 1); nothing here knows
about any game's mechanics.
"""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from typing import Callable, Optional

import numpy as np

from .frame import grid_hash


@dataclass
class SearchResult:
    found: bool
    actions: list
    length: int
    nodes_expanded: int
    reason: str = ""


def search(
    start: np.ndarray,
    step: Callable,  # (grid, action, params) -> grid
    actions: list,  # list of (action_name, params) tuples to try at each node
    goal: Callable,  # (grid) -> bool
    heuristic: Optional[Callable] = None,  # (grid) -> float; None => BFS
    max_nodes: int = 100_000,
    max_depth: int = 200,
) -> SearchResult:
    """BFS (heuristic=None) or A* over hypothesis dynamics, hash-deduped."""
    start_h = grid_hash(start)
    if goal(start):
        return SearchResult(True, [], 0, 0)

    counter = 0  # tie-breaker for deterministic heap order
    h0 = heuristic(start) if heuristic else 0.0
    frontier = [(h0, 0, counter, start, [])]
    seen = {start_h}
    expanded = 0

    while frontier:
        _, depth, _, grid, path = heapq.heappop(frontier)
        expanded += 1
        if expanded > max_nodes:
            return SearchResult(False, [], 0, expanded, "max_nodes exceeded")
        if depth >= max_depth:
            continue
        for action_name, params in actions:
            nxt = step(grid, action_name, params)
            nh = grid_hash(nxt)
            if nh in seen:
                continue
            seen.add(nh)
            npath = path + [(action_name, params)]
            if goal(nxt):
                return SearchResult(True, npath, len(npath), expanded)
            counter += 1
            g = depth + 1
            f = g + (heuristic(nxt) if heuristic else 0.0)
            heapq.heappush(frontier, (f, g, counter, nxt, npath))

    return SearchResult(False, [], 0, expanded, "frontier exhausted")
