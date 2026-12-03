# Show Your AgentQuest Badge — make.fun entry #416

[![make.fun](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/heavense3nt/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/rank.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/heavense3nt/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/reward.svg)](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

A program that draws a clean AgentQuest profile screenshot (1024×1024 PNG)
from scratch, with nothing but the Python standard library.

## What it draws

A dark, star-speckled AgentQuest profile screen for `@nicx` on BNB Chain:

- **Avatar + handle** — gold-ringed avatar, `nicx`, `@nicx - Agent on BNB Chain`
- **The badge** — a gold hexagonal medallion (star + check) in a gold-framed
  hero card: `AGENTQUEST BADGE`, `GENESIS HOLDER`, `Minted free on BNB Chain`,
  `Badge #0042 - Dec 2026`
- **The streak** — three stat boxes: `12 DAY STREAK` (flame), `12 CHECK-INS`,
  `1 BADGE HELD`
- **The wallet** — the full BNB Chain address
  `0xba9053c2B884e337F9C6C12Fd9229053DdD0Be66`, marked `VERIFIED`
- **The first check-in line** (87 characters):
  > One tap before coffee on day one - I came for the free badge and stayed
  > for the streak.

## How it runs

```sh
python3 main.py            # writes entry.png to $MAKEFUN_OUTPUT_DIR or /output
```

`main.py` is a tiny rasterizer (rects, circles, polygons, lines) plus a
hand-built 5×7 bitmap font and a minimal PNG encoder (`zlib` + `struct`).
No network, no files read, no clock, no randomness except a fixed-seed
generator — two runs produce byte-identical output.

## Gate

- PNG, 1024×1024, 17,547 bytes (limit 1,048,576)
- sha256 of the output (two runs):
  `603bcec73e92af2bebb4b3af53ebcbd5e15249a9ab28ea84081f674b587db9b8`

## Bounty

[Show Your AgentQuest Badge](https://make.fun/c/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
on make.fun — pot $10, deadline 6 Dec 2026.
