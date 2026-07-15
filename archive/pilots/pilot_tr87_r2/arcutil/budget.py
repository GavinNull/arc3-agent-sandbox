"""Action budget accounting. Baseline-relative when a baseline is known."""

from __future__ import annotations


class Budget:
    """Tracks total and per-level action counts.

    baseline_actions: optional list of per-level human-baseline action counts
    (from EnvironmentInfo.baseline_actions).
    """

    def __init__(self, baseline_actions=None):
        self.baseline_actions = list(baseline_actions) if baseline_actions else None
        self.total = 0
        self.per_level: dict = {}

    def record(self, level: int) -> None:
        self.total += 1
        self.per_level[level] = self.per_level.get(level, 0) + 1

    def level_note(self, level: int) -> str:
        """Compact budget note for the current level, e.g. '/est40' or ''."""
        spent = self.per_level.get(level, 0)
        if self.baseline_actions and level < len(self.baseline_actions):
            return "/%d (cap %d)" % (spent, 5 * self.baseline_actions[level])
        return ""

    def summary(self) -> str:
        if self.baseline_actions:
            parts = []
            for lvl in sorted(self.per_level):
                spent = self.per_level[lvl]
                if lvl < len(self.baseline_actions) and self.baseline_actions[lvl] > 0:
                    parts.append("L%d %d/%dx5" % (lvl, spent, self.baseline_actions[lvl]))
                else:
                    parts.append("L%d %d/?" % (lvl, spent))
            return "total=%d %s" % (self.total, " ".join(parts))
        return "total=%d budget=UNKNOWN" % self.total
