# The World in One Page — Friday 4 December 2026

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/nguyenhuong74/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/nguyenhuong74/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

A newspaper front page summing up the world news of Friday 4 December 2026 in one 1024x1024 image: Bitcoin's crash to $42,000, the strongest El Niño on record, deadly strikes on Kyiv, Nvidia's boss grilled in the Senate, Houthi strike fears in the Middle East, and Edmundo González returning to Venezuela.

`main.py` draws the page from scratch with a hand-defined bitmap font and encodes the PNG using only the Python standard library (`zlib`/`struct`). No network, deterministic output.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (creating `/output` if needed). For a local test, set `MAKEFUN_OUTPUT_DIR` to another directory:

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
