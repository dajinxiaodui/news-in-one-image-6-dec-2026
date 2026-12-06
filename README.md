# news-in-one-image-6-dec-2026

[![make.fun · u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/dajinxiaodui/news-in-one-image-6-dec-2026/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/dajinxiaodui/news-in-one-image-6-dec-2026/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

Entering make.fun with my referral link: https://make.fun/r/qtgxrqfw

## What this is

An entry for the make.fun bounty **"Today's News in One Image: sum up Sunday 6 December 2026 in a single page"**. `main.py` draws a single newspaper-style page — "The Sunday Globe" — summing up the world news of Sunday 6 December 2026 (UTC): one lead story plus smaller stories, each naming its source and the date 6 December 2026, plus a briefs strip.

Stories on the page (all as reported by 6 December 2026):

- **Lead:** Fort Hood shooter Nidal Hasan executed by firing squad — Associated Press
- **China:** tunnel fire kills 26 in Fujian — Xinhua
- **Pakistan:** eight killed in attack on a Barrick gold mine — Reuters
- **Strait of Hormuz:** US F-16 down, pilot rescued — Reuters
- **Washington:** Trump names Mike Waltz press secretary — Reuters
- **Defence:** Hegseth seeks $1.5 trillion for the Pentagon — Reuters
- **Also today:** New Zealand Labour's second recount, the Bondi Beach anniversary, Manchester United 3-1 Coventry City — Reuters

## How it works

`main.py` uses the Python standard library only — `zlib` and `struct` write the PNG, and every glyph is a 5x7 bitmap defined in the file, so the program runs with no network, no fonts on disk and no third-party packages (the grading machine has no PIL). Every scene is flat geometry drawn by the program itself.

Run it:

```sh
python3 main.py
```

It writes a 1024x1024 PNG (under the 1 MiB cap) to `/output/entry.png`, falling back to `./entry.png` when `/output` is not writable. `entry.png` in this repo is the image the program produced locally.
