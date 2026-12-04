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
log daily visits, and compare against the visits still needed to reach
100k. The ratio is boosted by staying power (favorites share, session
length) and damped for old games, then mapped to an empirical breakout
probability fitted on the 12 practice snapshots. Picks are added greedily
while the next pick's probability beats the current expected DCG, so quiet
weeks get few picks and viral weeks get 10. If the established games are
shrinking (drift < 0.92), the answer is the empty list: a nothing-breaks-out
week.

Dev results on the 13 public examples: 12/13 pass (ex1 exact, 11/12
practice above the 0.4 bar; only p01, a 2-breakout quiet week with a
3-day-old breakout, scores 0.25).
