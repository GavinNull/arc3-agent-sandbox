"""play.py — the sole agent/human interface to ARC-AGI-3 environments.

Contract: raw grids never reach stdout (only `frame --to FILE` writes them to
disk). Every act summary is capped at BYTES_PER_ACTION_STDOUT bytes.

Session model: `runs/_current.json` points at the active run directory.
Local backend rebuilds state by deterministic replay of transitions.jsonl;
api backend reattaches via persisted card_id/guid.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from arcutil.budget import Budget
from arcutil.diff import grid_diff, summarize_transition
from arcutil.frame import grid_hash, load_frame, save_frame
from arcutil.hypothesis import load_hypothesis
from arcutil.log import RunLog
from arcutil.objects import ObjectTracker, extract_objects

import os

RUNS_ROOT = Path(os.environ.get("ARC3_RUNS_ROOT", REPO_ROOT / "runs"))
ENVS_DIR = Path(os.environ.get("ARC3_ENVS_DIR", REPO_ROOT / "environment_files"))
POINTER = RUNS_ROOT / "_current.json"


# ---------------------------------------------------------------- session
def _load_session() -> dict:
    if not POINTER.exists():
        _die("no open session (run: play.py open <game_id>)")
    ptr = json.loads(POINTER.read_text(encoding="utf-8"))
    sess_path = Path(ptr["run_dir"]) / "session.json"
    return json.loads(sess_path.read_text(encoding="utf-8"))


def _save_session(sess: dict) -> None:
    run_dir = Path(sess["run_dir"])
    (run_dir / "session.json").write_text(json.dumps(sess, indent=2), encoding="utf-8")
    RUNS_ROOT.mkdir(exist_ok=True)
    POINTER.write_text(json.dumps({"run_dir": sess["run_dir"]}), encoding="utf-8")


def _die(msg: str) -> None:
    print(f"error: {msg}")
    sys.exit(1)


def _make_adapter(sess: dict):
    if sess["backend"] == "local":
        from bridge.adapter_local import LocalAdapter
        return LocalAdapter(ENVS_DIR, seed=sess.get("seed", 0))
    from bridge.adapter_api import ApiAdapter
    api = sess.get("api", {})
    a = ApiAdapter(api_key=api.get("api_key"), card_id=api.get("card_id"),
                   guid=api.get("guid"), base_url=api.get("base_url"),
                   tags=sess.get("tags") or None, cookies=api.get("cookies"))
    a.game_id = api.get("game_id")
    a._baseline = api.get("baseline_actions")
    return a


def _attach(sess: dict):
    """Return an adapter positioned at the current session state.

    Local: open + replay all logged actions. API: stateless reattach.
    """
    adapter = _make_adapter(sess)
    log = RunLog(Path(sess["run_dir"]))
    if sess["backend"] == "local":
        adapter.open(sess["game_id"])
        actions = [(r["action"], r.get("params")) for r in log.read_all()]
        adapter.replay(actions)
    return adapter, log


def _budget(sess: dict, log: RunLog) -> Budget:
    b = Budget(sess.get("baseline_actions"))
    for r in log.read_all():
        b.record(r["level"])
    return b


def _tracked_objects(log: RunLog, sess: dict, extra_grid=None):
    """Rebuild the persistent-id object tracker over all stored frames."""
    tracker = ObjectTracker()
    frames_dir = log.frames_dir
    paths = sorted(frames_dir.glob("*.json"))
    objs = []
    for p in paths:
        objs = tracker.update(extract_objects(load_frame(p)))
    if extra_grid is not None:
        objs = tracker.update(extract_objects(extra_grid))
    return tracker, objs


def _annotate_ids(diff: dict, before_objs: list, after_objs: list) -> None:
    """Attach persistent obj ids to diff entries where resolvable."""
    def find(objs, color, at):
        hits = [o for o in objs if (color is None or o.color == color)
                and list(o.top_left) == list(at)]
        if len(hits) == 1:
            return "id?" if hits[0].uncertain else "#%d" % hits[0].id
        return None
    for it in diff["moved"]:
        it["id"] = find(after_objs, it["color"], it["to"])
    for it in diff["removed"]:
        it["id"] = find(before_objs, it["color"], it["at"])
    for it in diff["added"]:
        it["id"] = find(after_objs, it["color"], it["at"])
    for it in diff["recolored"]:
        it["id"] = find(after_objs, it["to"], it["at"])


# ---------------------------------------------------------------- act core
def _parse_action(tokens: list) -> tuple:
    """Parse ['ACTION3'] or ['click', R, C] -> (action_name, params)."""
    a = tokens[0].upper()
    if a == "CLICK":
        if len(tokens) != 3:
            _die("usage: click R C")
        r, c = int(tokens[1]), int(tokens[2])
        if not (0 <= r <= 63 and 0 <= c <= 63):
            _die("click out of range: coordinates must be 0..63")
        return "ACTION6", {"x": c, "y": r}  # engine x=col, y=row
    if a == "ACTION6":
        if len(tokens) == 3:
            r, c = int(tokens[1]), int(tokens[2])
            return "ACTION6", {"x": c, "y": r}
        _die("ACTION6 requires coordinates: use `click R C`")
    if a in ("ACTION1", "ACTION2", "ACTION3", "ACTION4", "ACTION5", "ACTION7", "RESET"):
        return a, None
    _die(f"unknown action {tokens[0]!r}")


def _do_one_action(sess, adapter, log, action, params, predict_path=None, guard_hyp=None):
    """Execute one action, log the transition, return (record, summary_str, guard_msg)."""
    t = len(log.read_all()) + 1
    before_path = log.frame_path(t - 1)
    before = load_frame(before_path)
    hash_before = grid_hash(before)

    guard_pred = None
    if guard_hyp is not None:
        guard_pred = guard_hyp.step(before, action, params)

    res = adapter.act(action, params)
    after = np.array(res.grid, dtype=np.int16)
    hash_after = save_frame(after, log.frame_path(t))

    prev_level = sess.get("level", 0)
    level = res.levels_completed
    level_change = None
    if level != prev_level:
        level_change = f"{prev_level}->{level}"
    score_signal = None
    if res.state in ("WIN", "GAME_OVER"):
        score_signal = res.state

    diff = grid_diff(before, after)
    tracker, after_objs = _tracked_objects(log, sess)
    # after frame already saved -> last update covered it; recompute before objs
    tb = ObjectTracker()
    before_objs = []
    for p in sorted(log.frames_dir.glob("*.json"))[:-1]:
        before_objs = tb.update(extract_objects(load_frame(p)))
    _annotate_ids(diff, before_objs, after_objs)

    prediction = None
    pred_note = ""
    if predict_path:
        pdata = json.loads(Path(predict_path).read_text(encoding="utf-8"))
        pgrid = np.array(pdata["grid"] if isinstance(pdata, dict) else pdata, dtype=np.int16)
        mask = np.ones_like(after, dtype=bool)
        if isinstance(pdata, dict) and "mask" in pdata:
            mask = np.array(pdata["mask"], dtype=bool)
        div = int(np.count_nonzero((pgrid != after) & mask)) if pgrid.shape == after.shape else -1
        prediction = {"hyp": Path(predict_path).name, "match": div == 0,
                      "divergence": None if div == 0 else div}
        pred_note = "predict: match" if div == 0 else f"predict: MISS ({div} cells)"

    guard_msg = None
    if guard_pred is not None:
        gdiv = (guard_pred != after)
        if getattr(guard_hyp, "scope", "full") == "partial":
            gdiv = gdiv & guard_hyp.mask(before)
        n = int(np.count_nonzero(gdiv))
        prediction = {"hyp": guard_hyp.id, "match": n == 0,
                      "divergence": None if n == 0 else n}
        if n:
            rs, cs = np.where(gdiv)
            r, c = int(rs[0]), int(cs[0])
            guard_msg = ("guard %s MISPREDICTION at step t=%d: %d cells, first (%d,%d) pred c%d obs c%d"
                         % (guard_hyp.id, t, n, r, c, int(guard_pred[r, c]), int(after[r, c])))
        pred_note = f"guard {guard_hyp.id}: " + ("ok" if n == 0 else "MISS")

    import time as _time
    rec = {
        "t": t, "level": level, "action": action, "params": params,
        "ts": round(_time.time(), 3),
        "hash_before": hash_before, "hash_after": hash_after,
        "no_op": diff["changed_cells"] == 0 and not level_change,
        "diff": {k: diff[k] for k in ("moved", "added", "removed", "recolored")},
        "bulk_change": diff["bulk_change"],
        "frame_before": f"frames/{t - 1:06d}.json", "frame_after": f"frames/{t:06d}.json",
        "level_change": level_change, "score_signal": score_signal,
        "state": res.state,
        "prediction": prediction,
    }
    log.append(rec)

    sess["level"] = level
    sess["state"] = res.state
    if sess["backend"] == "api":
        sess["api"] = adapter.session_state()
    _save_session(sess)

    budget = _budget(sess, log)
    summary = summarize_transition(
        t, level, budget.per_level.get(level, 0), "", action if not params else
        f"{action} ({params.get('y')},{params.get('x')})",
        diff, hash_before, hash_after, level_change, score_signal, pred_note)
    return rec, summary, guard_msg


# ---------------------------------------------------------------- commands
def cmd_open(args):
    if args.backend == "local":
        from bridge.adapter_local import LocalAdapter
        adapter = LocalAdapter(ENVS_DIR, seed=args.seed)
    else:
        from bridge.adapter_api import ApiAdapter
        adapter = ApiAdapter(tags=[args.tag] if args.tag else None)
    res = adapter.open(args.game_id)
    log = RunLog.create(RUNS_ROOT, args.game_id)
    grid = np.array(res.grid, dtype=np.int16)
    h = save_frame(grid, log.frame_path(0))
    sess = {
        "game_id": args.game_id, "backend": args.backend, "seed": args.seed,
        "run_dir": str(log.run_dir), "tags": [args.tag] if args.tag else [],
        "level": res.levels_completed, "state": res.state,
        "win_levels": res.win_levels,
        "available_actions": res.available_actions,
        "baseline_actions": adapter.baseline_actions(),
    }
    if args.backend == "api":
        sess["api"] = adapter.session_state()
    _save_session(sess)
    objs = extract_objects(grid)
    print(f"opened {args.game_id} backend={args.backend} run={log.run_dir.name}")
    print(f"state={res.state} level={res.levels_completed}/{res.win_levels} "
          f"actions_available={res.available_actions} hash={h} objects={len(objs)}")


def cmd_state(args):
    sess = _load_session()
    log = RunLog(Path(sess["run_dir"]))
    recs = log.read_all()
    budget = _budget(sess, log)
    level = sess.get("level", 0)
    print(f"game={sess['game_id']} backend={sess['backend']} run={Path(sess['run_dir']).name}")
    print(f"state={sess.get('state')} level={level}/{sess.get('win_levels')} "
          f"actions_this_level={budget.per_level.get(level, 0)} total={len(recs)}")
    print("budget: " + budget.summary())
    paths = sorted(log.frames_dir.glob("*.json"))
    if paths:
        grid = load_frame(paths[-1])
        _, objs = _tracked_objects(log, sess)
        by_color = {}
        for o in objs:
            by_color.setdefault(o.color, []).append(o)
        shown = 0
        for color in sorted(by_color):
            if shown >= 6:
                print(f"  … +{len(objs) - sum(len(v) for k, v in by_color.items() if k < color)} more objects")
                break
            group = by_color[color]
            ids = ", ".join("#%d %s@(%d,%d)" % (o.id, "%dx%d" % o.size, o.top_left[0], o.top_left[1])
                            for o in group[:4])
            extra = f" +{len(group) - 4}" if len(group) > 4 else ""
            print(f"  c{color}: {ids}{extra}")
            shown += 1


def cmd_act(args):
    sess = _load_session()
    action, params = _parse_action(args.action)
    adapter, log = _attach(sess)
    _, summary, _ = _do_one_action(sess, adapter, log, action, params,
                                   predict_path=args.predict)
    print(summary)


def cmd_batch(args):
    sess = _load_session()
    plan = [ln.strip() for ln in Path(args.plan).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]
    guard = None
    if args.guard:
        guard = load_hypothesis(REPO_ROOT / "hypotheses" / sess["game_id"], args.guard)
    adapter, log = _attach(sess)
    for i, line in enumerate(plan, 1):
        action, params = _parse_action(line.split())
        rec, _, guard_msg = _do_one_action(sess, adapter, log, action, params, guard_hyp=guard)
        if guard_msg:
            print(f"batch stopped at line {i}/{len(plan)} ({line})")
            print(guard_msg)
            return
    recs = log.read_all()
    last = recs[-1]
    print(f"batch done: {len(plan)} actions, t={last['t']} L{last['level']} "
          f"state={last['state']} hash={last['hash_after']}")


def cmd_reset(args):
    sess = _load_session()
    print("reset semantics (see docs/env-semantics.md): RESET counts as 1 action+1 reset "
          "on scorecards; level_reset unless 0 actions taken or WIN (then full_reset).")
    if args.hard:
        # Hard reset = abandon this run's env state by starting a fresh run dir.
        ns = argparse.Namespace(game_id=sess["game_id"], backend=sess["backend"],
                                seed=sess.get("seed", 0),
                                tag=(sess.get("tags") or [None])[0])
        cmd_open(ns)
        return
    adapter, log = _attach(sess)
    _, summary, _ = _do_one_action(sess, adapter, log, "RESET", None)
    print(summary)


def cmd_log(args):
    sess = _load_session()
    log = RunLog(Path(sess["run_dir"]))
    recs = log.read_all()
    if args.level is not None:
        recs = [r for r in recs if r["level"] == args.level]
    for r in recs[-args.last:]:
        print(log.compact_line(r))
    if not recs:
        print("(no transitions)")


def cmd_frame(args):
    sess = _load_session()
    log = RunLog(Path(sess["run_dir"]))
    paths = sorted(log.frames_dir.glob("*.json"))
    if not paths:
        _die("no frames recorded")
    src = paths[-1]
    grid = load_frame(src)
    if args.to:
        dest = Path(args.to)
        save_frame(grid, dest)
    else:
        dest = src
    print(f"{dest} hash={grid_hash(grid)} shape={grid.shape[0]}x{grid.shape[1]}")


def cmd_baseline(args):
    sess = _load_session()
    b = sess.get("baseline_actions")
    if b:
        print("baseline_actions per level: " + " ".join(str(x) for x in b))
    else:
        print("UNKNOWN")


def cmd_scorecard(args):
    sess = _load_session()
    adapter = _make_adapter(sess)
    info = adapter.scorecard_info()
    sc = info.pop("scorecard", None)
    print(json.dumps(info))
    if sc:
        keep = {k: sc.get(k) for k in ("card_id", "score", "total_actions", "api_key") if k in sc}
        print(json.dumps(keep)[:400])


def cmd_close(args):
    sess = _load_session()
    log = RunLog(Path(sess["run_dir"]))
    recs = log.read_all()
    budget = _budget(sess, log)
    summary = {
        "game_id": sess["game_id"], "backend": sess["backend"],
        "total_actions": len(recs),
        "resets": sum(1 for r in recs if r["action"] == "RESET"),
        "final_level": sess.get("level", 0), "win_levels": sess.get("win_levels"),
        "final_state": sess.get("state"),
        "per_level_actions": budget.per_level,
    }
    if sess["backend"] == "api":
        try:
            adapter = _make_adapter(sess)
            closed = adapter.close()
            if closed:
                summary["scorecard"] = {k: closed.get(k) for k in ("card_id", "score") if k in closed}
                summary["scorecard_url"] = f"{adapter.base_url}/scorecards/{adapter.card_id}"
        except Exception as e:
            summary["scorecard_error"] = str(e)[:200]
    (Path(sess["run_dir"]) / "summary.json").write_text(json.dumps(summary, indent=2),
                                                        encoding="utf-8")
    if POINTER.exists():
        POINTER.unlink()
    print(json.dumps(summary))


# ---------------------------------------------------------------- main
def main(argv=None):
    p = argparse.ArgumentParser(prog="play.py")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("open")
    sp.add_argument("game_id")
    sp.add_argument("--backend", choices=["local", "api"], default="local")
    sp.add_argument("--tag", default=None)
    sp.add_argument("--seed", type=int, default=0)
    sp.set_defaults(fn=cmd_open)

    sp = sub.add_parser("state")
    sp.set_defaults(fn=cmd_state)

    sp = sub.add_parser("act")
    sp.add_argument("action", nargs="+")
    sp.add_argument("--predict", default=None)
    sp.set_defaults(fn=cmd_act)

    sp = sub.add_parser("batch")
    sp.add_argument("plan")
    sp.add_argument("--guard", default=None)
    sp.set_defaults(fn=cmd_batch)

    sp = sub.add_parser("reset")
    sp.add_argument("--hard", action="store_true")
    sp.set_defaults(fn=cmd_reset)

    sp = sub.add_parser("log")
    sp.add_argument("--last", type=int, default=20)
    sp.add_argument("--level", type=int, default=None)
    sp.set_defaults(fn=cmd_log)

    sp = sub.add_parser("frame")
    sp.add_argument("--to", default=None)
    sp.set_defaults(fn=cmd_frame)

    sp = sub.add_parser("baseline")
    sp.set_defaults(fn=cmd_baseline)

    sp = sub.add_parser("scorecard")
    sp.set_defaults(fn=cmd_scorecard)

    sp = sub.add_parser("close")
    sp.set_defaults(fn=cmd_close)

    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
