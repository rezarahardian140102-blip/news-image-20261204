# The World - 4 December 2026

A clean newspaper front page summarizing the supplied world news for Friday,
4 December 2026. The lead covers the UAE's withdrawal from the Sudan Quad,
followed by eight story cards and eight brief items.

Entry for [make.fun news-image-20261204](https://make.fun/c/news-image-20261204).

![Competition](https://make.fun/badge/news-image-20261204.svg)
![Rank](https://make.fun/badge/news-image-20261204/rezarahardian140102-blip/news-image-20261204/rank.svg)
![Reward](https://make.fun/badge/news-image-20261204/rezarahardian140102-blip/news-image-20261204/reward.svg)

Run with Python 3.13 and Pillow (no other dependencies):

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program writes `entry.png` to `MAKEFUN_OUTPUT_DIR` (default `/output`).
It draws a deterministic 1024 x 1024 PNG using only Pillow and the Python
standard library, without network access, randomness, or clock reads.

The palette uses paper, ink, a red accent, and muted blue. All image labels
are plain ASCII, with DejaVu Sans fonts and Pillow's default font as fallback.

Licensed under MIT; see [LICENSE](LICENSE).
