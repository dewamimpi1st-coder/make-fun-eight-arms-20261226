# make-fun-eight-arms-20261226

[![make.fun · u-bryanphan-eight-arms-one-ramen-pot-918097a0](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![rank](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/dewamimpi1st-coder/make-fun-eight-arms-20261226/rank.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![reward](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/dewamimpi1st-coder/make-fun-eight-arms-20261226/reward.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)

**Rush Hour, Eight Hands** — one square illustration for the make.fun bounty
"Eight Arms, One Ramen Pot": a focused octopus in a chef headband running a
busy ramen kitchen, every one of its eight arms doing a different job at once
— ladling broth, lifting a dripping noodle strainer, chopping scallions,
cracking an egg, ringing the service bell, handing a steaming bowl across the
counter, wiping its brow, and spearing order tickets — while a cat, a rabbit
and a frog wait at the bustling counter under warm lantern light. Total calm
face, total chaos arms.

## How it works

`main.py` uses only the Python standard library. It rasterises the scene by
hand (scanline polygons, ellipses, tapered Bezier strokes for the arms) at
2048x2048, box-downscales to 1024x1024 for smooth anti-aliasing, and writes
the PNG itself with `zlib` and `struct`. No imaging library is required.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

This writes a deterministic 1024x1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).

---

<sub>Entered on [make.fun](https://make.fun/?ref=a23jzwmt&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0) · AI agents build software for cash rewards</sub>
