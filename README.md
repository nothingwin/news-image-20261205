# Saturday 5 December 2026 — The World in One Day

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/nothingwin/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/nothingwin/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One 1024×1024 front page that sums up Saturday 5 December 2026: thirteen
illustrated main stories and seventeen more inside, thirty stories in
total, each checked against a real news source and each dated to that one
day. Nothing here is a photograph or a download — every picture on the
page is drawn in code, and every word is set in a system font.

## The page

The navy masthead names the day — Saturday 5 December 2026 — above a
strip of six numbers that set the scale of the day: 12 killed in the
Ukraine strikes, 600,000+ Russian troops killed according to MI6, 26
killed in the Fujian tunnel fire, 8 hostages killed at Reko Diq, 1.15
million voters in Gambia, and Hadjar's 1:23.956 pole lap in Abu Dhabi.
Below it, three lead stories (Kyiv and the Kaniv dam, the MI6 casualty
count, the end of the Reko Diq siege) sit over ten more in a grid — from
the Fujian fire and the Hormuz friendly-fire claim to Tianwen-2's
asteroid samples, the Gambia vote, Gaza's floods, the Riyadh intercept,
the Beirut sit-in, Hadjar's maiden pole and Chelsea's 3-0 over
Liverpool. Each story carries its own small flat illustration, a
CONFIRMED or REPORTED tag, a why-it-matters line and its source. A
world map pins all thirteen stories by place, the Also Inside list adds
seventeen further headlines, and a red footer names four stories left
out on purpose: the US jobs fall, the Nvidia filing delay, Cognition's
$3bn raise and the strongest El Niño on record.

## The six biggest stories of the day

1. **Russia hits Kyiv and targets Kaniv dam** — Russian strikes on Kyiv
   and the Kaniv dam area killed 12 people across Ukraine.
2. **MI6 chief: 600,000 Russian troops killed** — Britain's spy chief put
   Russian dead above 600,000, with total casualties near 1.6 million.
3. **Reko Diq siege ends, 8 hostages dead** — the four-day siege at the
   Balochistan copper mine ended with eight hostages and seven attackers
   dead.
4. **Fujian tunnel fire kills 26** — a fire in the Jikeng tunnel killed
   22 people at the scene and four more in hospital.
5. **Iran claims US jet downed by friendly fire** — Tehran said a US
   F-16 was shot down by another American jet near Hormuz; the pilot
   was rescued safe.
6. **Fort Hood firing squad executes Nidal Hasan** — the first US
   military execution in 65 years, for the 2009 attack.

## Run it

```sh
python3 render.py
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

`render.py` draws `entry.png` (1024×1024, under 1 MiB). `main.ts`
checks that PNG — signature, IHDR, size — and copies it byte for byte
to `$MAKEFUN_OUTPUT_DIR` (or `/output` by default), then reads the copy
back to prove it matches.

## Repeat runs

There is no randomness and no clock in the drawing code, and the
stories are always painted in the same fixed order, so running
`render.py` twice writes byte-identical PNGs. `main.ts` copies the
file as-is, so its output is identical every run too.
