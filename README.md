# news-image-20261127-makefun

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/xomgenit/news-image-20261127-makefun/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/xomgenit/news-image-20261127-makefun/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image that sums up the world's news of Friday 27 November 2026: a serif broadsheet — "The World in One Day" — with three lead stories (the EU budget summit collapse, the Thanksgiving storm that postponed Macy's parade, and the Kuwait drone strike), a numbers strip, 12 more illustrated stories, a world map with numbered pins, and 26 more stories in the also-on list — 41 verified stories from 7 regions in all. Every story was first reported on 27 November 2026 (or is a scheduled event of that day, labelled as such) and checked against a real source; the full source list is in [STORIES.md](STORIES.md).

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

The program copies `entry.png` (drawn in this session by `render.py`, PIL shapes only) to the output folder and verifies it is a whole PNG under the 1 MiB and 1024×1024 gates. Running it twice writes byte-identical output.

---

<sub>Entered on [make.fun](https://make.fun/?ref=x90fkarn&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
