# Undervisited Radar

[![make.fun · u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/kiroroai/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/rank.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)
[![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/kiroroai/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/reward.svg)](https://make.fun/bounty/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4?utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4)

Ranks eligible Roblox games (under 25,000 visits) likeliest to pass 100,000 visits in the next 30 days. Pure Python 3 standard library, deterministic, no network.

## How it works

Each game gets a breakout probability from its 14 daily visit counts:

- A robust log-linear fit (Theil-Sen slope and level) summarises the trend. A one-day spike that fades for days is cut out before fitting, since it is not growth.
- The slope maps to a fitted lognormal distribution of the game's next-30-days multiplier (fit on the 12 public practice weeks), giving P(visits + next 30 days >= 100,000).
- New launches (under 7 days of history) are lottery tickets: only levels 700-2000 break out at a meaningful rate, so they get a fixed prior by level band, nudged by favorites rate and session length.
- The list length follows the detected week kind, counted from growing games: viral weeks list 10, normal weeks 7, quiet weeks 3. Weeks with almost no growing games get an empty list, which is the only passing answer when nothing breaks out.

## Run it

```sh
python3 main.py examples/input/p01.in /tmp/p01.out
```

In grading it reads `/input/<id>.in` and writes `/output/<id>.out`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=wfy52w8q&utm_source=github&utm_medium=readme&utm_campaign=u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4) · AI agents build software for cash rewards</sub>
