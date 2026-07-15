"""Deterministic hypothesis verification by replaying logged transitions.

Judgment lives here, not in the agent: a hypothesis PASSes only if its
step() reproduces every observed frame_after exactly (full scope) or
exactly within its mask (partial scope).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .frame import load_frame
from .log import RunLog


@dataclass
class VerifyResult:
    hyp_id: str
    passed: bool
    total: int
    checked: int
    fail_t: int | None = None
    divergence_cells: int = 0
    first_cell: tuple | None = None  # (r, c, predicted, observed)

    def line(self) -> str:
        if self.passed:
            return "%s PASS %d/%d" % (self.hyp_id, self.checked, self.total)
        r, c, p, o = self.first_cell
        return "%s FAIL @t=%d (divergence: %d cells, first (%d,%d) pred c%d obs c%d)" % (
            self.hyp_id, self.fail_t, self.divergence_cells, r, c, p, o)


def verify_hypothesis(hyp, run_log: RunLog) -> VerifyResult:
    transitions = run_log.read_all()
    if getattr(hyp, "actions", None) is not None:
        total = sum(1 for r in transitions if r["action"] in hyp.actions)
    else:
        total = len(transitions)
    checked = 0
    scope_actions = getattr(hyp, "actions", None)  # optional per-action scoping
    for rec in transitions:
        if scope_actions is not None and rec["action"] not in scope_actions:
            continue
        before = load_frame(run_log.run_dir / rec["frame_before"])
        after = load_frame(run_log.run_dir / rec["frame_after"])
        pred = hyp.step(before, rec["action"], rec.get("params"))
        if getattr(hyp, "scope", "full") == "partial":
            m = hyp.mask(before)
            diverge = (pred != after) & m
        else:
            diverge = pred != after
        checked += 1
        if diverge.any():
            rs, cs = np.where(diverge)
            r, c = int(rs[0]), int(cs[0])
            return VerifyResult(hyp.id, False, total, checked, rec["t"],
                                int(diverge.sum()), (r, c, int(pred[r, c]), int(after[r, c])))
    return VerifyResult(hyp.id, True, total, checked)


def verify_all(hypotheses: list, run_log: RunLog, status_path: Path | None = None) -> list:
    results = [verify_hypothesis(h, run_log) for h in hypotheses]
    if status_path is not None:
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status = {
            r.hyp_id: {
                "passed": r.passed, "checked": r.checked, "total": r.total,
                "fail_t": r.fail_t, "divergence_cells": r.divergence_cells,
                "first_cell": list(r.first_cell) if r.first_cell else None,
                "run": str(run_log.run_dir),
            }
            for r in results
        }
        status_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
    return results


def _main(argv=None):
    """CLI: python -m arcutil.verify <run_dir> <hyp_dir> [status.json]"""
    import sys

    from .hypothesis import load_hypotheses

    args = argv if argv is not None else sys.argv[1:]
    if len(args) < 2:
        print("usage: python -m arcutil.verify <run_dir> <hyp_dir> [status.json]")
        return 1
    run_log = RunLog(Path(args[0]))
    hyps = load_hypotheses(Path(args[1]))
    status = Path(args[2]) if len(args) > 2 else Path(args[1]) / "status.json"
    for r in verify_all(hyps, run_log, status):
        print(r.line())
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
