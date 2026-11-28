[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/Revaaa28/makefun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/Revaaa28/makefun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# makefun-news-image-20261128

[![License: MIT](https://img.shields.io/github/license/Revaaa28/makefun-news-image-20261128)](LICENSE)
[![Repo size](https://img.shields.io/github/repo-size/Revaaa28/makefun-news-image-20261128)](https://github.com/Revaaa28/makefun-news-image-20261128)
[![Last commit](https://img.shields.io/github/last-commit/Revaaa28/makefun-news-image-20261128)](https://github.com/Revaaa28/makefun-news-image-20261128/commits/main)

One image that sums up the world's news of **Saturday, 28 November 2026** —
38 stories across 11 regions, led by Taiwan's final election counts,
Ukraine's biggest drone night (162 launched, 141 downed), and the Kunar
school blast (7 killed, 90+ wounded). Built for the make.fun competition:

https://make.fun/c/news-image-20261128

Bounty page: https://make.fun/bounty/news-image-20261128

## Files

- `entry.png` — the poster, 1024×1024, under 1 MiB.
- `draw.py` — the PIL renderer that drew it (2x supersampling, 2048→1024
  Lanczos). Run `python3 draw.py entry.png` to reproduce it byte-identically.
- `main.py` — the entrypoint: standard library only, copies `entry.png` to
  the output directory (`MAKEFUN_OUTPUT_DIR`, default `out/`). Deterministic.

## The poster

- Giant date masthead: **SATURDAY, 28 NOVEMBER 2026**
- 3 heroes (Taiwan votes, Ukraine drone night, Kunar school blast) +
  a dark **THE DAY IN NUMBERS** panel as the 4th hero column
- 10 pictured cards with PLACE · FIELD kickers and
  OFFICIAL / REPORTED / ON RECORD / CLAIM chips
- 25 more stories in two columns, a 6-stop UTC timeline, a pinned world
  map, a DATE CHECK strip naming what was left out (and why), and a
  HOW SURE footer explaining every chip

All figures are wire-reported for 28 November 2026 (UTC); the Libertadores
final is shown as a 20:00 UTC tonight fixture — no result is claimed.
Drawn scenes, not photos.
