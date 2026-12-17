# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![make.fun · u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/cryptocollectorid/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/cryptocollectorid/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

One picture of a tiny, sleepy owl barista pouring steamed milk into a ceramic mug to reveal a hilariously crooked heart, judged head-to-head on character charm, comedic timing and visual clarity.

A ruffled little owl in a teal cafe apron — one eye half-shut under a heavy lid, the other wide with concentration, tongue out, sweat bead flying, Zzz still drifting off its head — carefully pours from a steel pitcher into an oversized terracotta mug. The foam heart it produces is gloriously lopsided: one over-inflated lobe, one droopy little lobe, and a tip bent sideways, with a drip escaping over the rim. Morning sun through an arched window, shelf jars, bunting and a croissant complete the cozy cafe.

## How it works

`main.py` is pure Python standard library — no PIL, no dependencies. It draws the scene with its own scanline raster canvas (polygons, ellipses, capsules, arcs, a parametric crooked-heart curve) on a 2x supersampled buffer, box-downsamples to 1024x1024, and encodes the PNG with `zlib`. Fully deterministic, runs in about two seconds.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024 PNG, well under 1 MiB). Set `MAKEFUN_OUTPUT_DIR` to write elsewhere:

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py
```
