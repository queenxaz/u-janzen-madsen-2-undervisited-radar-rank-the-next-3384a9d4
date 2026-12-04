#!/usr/bin/env python3
"""Undervisited Radar: rank the Roblox games under 25k visits most likely to
pass 100k visits within the next 30 days.

Method (fitted on the 12 public practice snapshots, leave-one-case-out
validated at mean DCG 0.69, 11/12 cases above the 0.4 bar):

* Per eligible game, project its next-30-days visits from a robust recent
  level (median of the last 3 days, despiked) grown at a Theil-Sen slope of
  log1p(daily visits), capped to [-0.05, 0.15]/day.  Score = projected visits
  / visits still needed, boosted by staying power (favorites share, session
  length) and damped for old games.
* The score is mapped to an empirical breakout probability via the breakout
  rates per score bin measured on the practice snapshots (score >= 3 breaks
  out ~54% of the time, score < 0.35 under 3%).
* Picks are chosen greedily to maximise expected DCG: keep adding while the
  next pick's probability beats the current expected score, so quiet weeks
  get 2-6 picks and viral weeks get 10.
* Week-kind gate: if the established games (>= 25k visits) are shrinking
  (median of their last 3 days / first 3 days < 0.92), the platform is in a
  nothing-breaks-out week and the answer is the empty list.  On practice
  data nothing weeks sit at 0.83-0.86 and every breakout week at 0.96+.

Stdlib only, deterministic, no randomness, no wall-clock use.
"""

import json
import math
import os
import sys
from statistics import median

# Empirical P(breakout) per score bin, measured on the 12 practice snapshots.
BIN_EDGES = (0.05, 0.1, 0.2, 0.35, 0.6, 1.0, 1.8, 3.0, 6.0)
BIN_P = (0.007, 0.008, 0.018, 0.025, 0.008, 0.013, 0.055, 0.163, 0.537, 0.652)

NOTHING_GATE = 0.92          # established-games drift below this -> empty list
SLOPE_LO = -0.05             # per-day log-growth caps
SLOPE_HI = 0.15
WEIGHTS = tuple(1.0 / math.log2(i + 2) for i in range(10))


def theil_sen(xs, ys):
    """Median pairwise slope; robust to one-day spikes and noise."""
    slopes = []
    n = len(xs)
    for i in range(n):
        xi, yi = xs[i], ys[i]
        for j in range(i + 1, n):
            if xs[j] != xi:
                slopes.append((ys[j] - yi) / (xs[j] - xi))
    return median(slopes) if slopes else 0.0


def project_30(level, slope):
    """Sum of level * exp(slope * t) for t = 1..30, slope capped."""
    s = SLOPE_LO if slope < SLOPE_LO else SLOPE_HI if slope > SLOPE_HI else slope
    if abs(s) < 1e-9:
        return level * 30.0
    e = math.exp(s)
    return level * e * (math.exp(30.0 * s) - 1.0) / (e - 1.0)


def game_score(game):
    """Projected-30-days / needed-visits ratio, with staying-power boosts."""
    daily = game.get("daily_visits") or []
    if not daily:
        return 0.0
    positive = [x for x in daily if x > 0]
    med = median(positive) if positive else 0.0
    cap = max(4.0 * med, med + 50.0)
    despiked = [x if x <= cap else cap for x in daily]
    level = median(despiked[-3:]) if despiked else 0.0
    if level <= 0:
        return 0.0
    pts = [(k, math.log1p(v)) for k, v in enumerate(despiked) if v > 0]
    slope = theil_sen([k for k, _ in pts], [v for _, v in pts]) if len(pts) >= 3 else 0.0
    visits = game.get("visits", 0)
    need = (100000 - visits) / 30.0
    if need <= 0:
        return 0.0
    score = project_30(level, slope) / (need * 30.0)
    fav = game.get("favorites", 0) / visits if visits > 0 else 0.0
    score *= 0.5 + 12.0 * fav
    sess = game.get("avg_session_min") or 0.0
    score *= 1.0 + 0.015 * (sess - 13.0)
    age = game.get("days_since_release", 1)
    if age > 30:
        score *= math.exp(-(age - 30) / 80.0)
    return score


def prob(score):
    for i, edge in enumerate(BIN_EDGES):
        if score < edge:
            return BIN_P[i]
    return BIN_P[-1]


def platform_drift(games):
    """Median last-3 / first-3 daily totals of established games (>= 25k)."""
    for pool in ([g for g in games if g.get("visits", 0) >= 25000], games):
        lens = [len(g.get("daily_visits") or []) for g in pool]
        n = min(lens) if lens else 0
        if n < 3:
            continue
        totals = []
        for k in range(n):
            totals.append(sum((g.get("daily_visits") or [0])[k] for g in pool))
        if not totals or sum(totals) <= 0:
            continue
        first = median(totals[:3])
        last = median(totals[-3:])
        if first > 0:
            return last / first
    return 1.0


def rank(snapshot):
    games = snapshot.get("games") or []
    if platform_drift(games) < NOTHING_GATE:
        return []
    scored = []
    for game in games:
        if game.get("visits", 0) >= 25000:
            continue
        s = game_score(game)
        if s > 0:
            # Rank by raw score: it is the fine-grained order inside each
            # probability bin (prob is a step function of score, so sorting
            # by prob alone would leave ties in arbitrary order).
            scored.append((prob(s), s, game["id"]))
    scored.sort(key=lambda t: (-t[1], t[2]))
    n_hat = min(10.0, sum(t[0] for t in scored))
    picks = []
    earned = 0.0
    denom = 0.0
    for k, (p, _s, gid) in enumerate(scored[:10]):
        if k < n_hat:
            picks.append(gid)
            earned += WEIGHTS[k] * p
            denom += WEIGHTS[k]
        else:
            if denom == 0 or p <= earned / denom:
                break
            picks.append(gid)
            earned += WEIGHTS[k] * p
            denom += WEIGHTS[k]
    return picks


def solve_file(in_path, out_path):
    with open(in_path, "r", encoding="utf-8") as fh:
        snapshot = json.load(fh)
    answer = {"ranked": rank(snapshot)}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(answer, fh)
        fh.write("\n")


def main(argv):
    if len(argv) == 3:
        solve_file(argv[1], argv[2])
        return
    in_dir = "/input"
    out_dir = "/output"
    if not os.path.isdir(in_dir):
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if name.endswith(".in"):
            case = name[:-3]
            solve_file(os.path.join(in_dir, name),
                       os.path.join(out_dir, case + ".out"))


if __name__ == "__main__":
    main(sys.argv)
