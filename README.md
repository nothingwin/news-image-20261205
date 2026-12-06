# The World in One Day — Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/nothingwin/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/nothingwin/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A one-day newspaper front page for the [make.fun news-image-20261205](https://make.fun/c/news-image-20261205) bounty: 13 main stories, 17 more inside, 30 stories in total — every one happened or was first reported on Saturday 5 December 2026.

## What it is

A flat-illustration front page (1024×1024 PNG): navy masthead, a "Saturday in Numbers" strip, three big illustrated stories, a grid of ten more, a world map with numbered pins 1–13, the "Also on Saturday — 17 more" list, and a red footer naming four stories that were *not* 5 December and were left out on purpose. All scenes are drawn with Pillow vector primitives — no photographs, no downloaded assets, system fonts only.

## The day's biggest stories

1. **Russia hits Kyiv and targets Kaniv dam** — missiles hit Kyiv and the Kaniv dam on the Dnipro, killing at least 12 across Ukraine.
2. **MI6: 600,000 Russian troops killed** — MI6 chief Blaise Metreweli tells the Doha Forum the toll since 2022, with 1.6m casualties in all.
3. **Reko Diq siege ends, 8 hostages dead** — Pakistani special forces end the mine-camp siege; gunmen killed 8 hostages before all 7 attackers died.
4. **Tunnel fire kills 26 in Fujian** — a truck fire in the Jikeng tunnel traps a bus; 26 dead.
5. **Iran blames friendly fire for US F-16 loss** — Tehran says another US F-16 shot it down near Hormuz; the pilot was rescued.
6. **Fort Hood shooter executed by firing squad** — Nidal Hasan, 56, executed at Fort Hood; first US military execution in 65 years.

## How to run

```sh
python3 render.py            # renders entry.png (1024x1024, deterministic)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # copies entry.png to out/
```

`main.ts` (Node 22, stdlib only) refuses with a stderr message if the picture is over 1 MiB or 1024×1024, and verifies the copy is byte-identical.

## Determinism

`render.py` uses no randomness, no timestamps, and a fixed drawing order — running it twice produces byte-identical PNGs.
