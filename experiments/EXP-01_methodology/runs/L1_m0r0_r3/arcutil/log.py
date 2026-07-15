"""Run directory management and transitions.jsonl I/O."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class RunLog:
    def __init__(self, run_dir: Path):
        self.run_dir = Path(run_dir)
        self.frames_dir = self.run_dir / "frames"
        self.transitions_path = self.run_dir / "transitions.jsonl"

    @staticmethod
    def create(runs_root: Path, game_id: str) -> "RunLog":
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        run_dir = Path(runs_root) / game_id / ts
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "frames").mkdir(exist_ok=True)
        return RunLog(run_dir)

    def append(self, record: dict) -> None:
        with open(self.transitions_path, "a", encoding="utf-8") as f:
            json.dump(record, f, separators=(",", ":"))
            f.write("\n")

    def read_all(self) -> list:
        if not self.transitions_path.exists():
            return []
        out = []
        with open(self.transitions_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    def frame_path(self, t: int) -> Path:
        return self.frames_dir / ("%06d.json" % t)

    def compact_line(self, rec: dict) -> str:
        """One-line compressed history entry."""
        d = rec.get("diff", {})
        parts = []
        for k in ("moved", "added", "removed", "recolored"):
            if d.get(k):
                parts.append("%s:%d" % (k[:3], len(d[k])))
        if d.get("bulk_change"):
            parts.append("bulk")
        detail = ",".join(parts) if parts else ("no_op" if rec.get("no_op") else "-")
        pred = rec.get("prediction")
        predtxt = ""
        if pred:
            predtxt = " pred:%s=%s" % (pred.get("hyp"), "ok" if pred.get("match") else "MISS")
        return "t=%03d L%d %s %s %s->%s%s%s" % (
            rec["t"], rec["level"], rec["action"],
            detail, rec["hash_before"], rec["hash_after"],
            (" LEVEL:" + str(rec["level_change"])) if rec.get("level_change") else "",
            predtxt,
        )
