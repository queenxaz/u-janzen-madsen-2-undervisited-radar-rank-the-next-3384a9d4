[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/queenxaz/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/queenxaz/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

# Undervisited Radar

Ranks the games under 25,000 visits most likely to pass 100,000 visits in
the next 30 days.

`main.py` (Python 3.13, stdlib only) reads `/input/<id>.in` and writes
`/output/<id>.out` (or takes `infile outfile` as arguments).

Method: per game, project the next 30 days from a robust recent level
(median of the last 3 days, despiked) grown at a Theil-Sen slope of
log daily visits, capped to [-0.05, 0.15]/day. The projected/needed ratio
is boosted by staying power (favorites share x20, session length) and
damped for old games, then mapped to an empirical breakout probability
per score bin (raw rates, floored at 0.007). Picks are added greedily
while the next pick's probability beats the current expected DCG.
Shrinking established games (drift < 0.92) mean an empty list.

Leave-one-case-out, bins refit per fold: mean DCG 0.70, 11/12 above 0.4,
6/9 above 0.6. Terms ablated held-out (fav 20 beat fav 12 by +0.013 mean DCG); ensembles and short-history
fixes tested and rejected.
