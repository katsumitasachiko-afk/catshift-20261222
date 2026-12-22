# Cat Night Shift — Convenience Store Cashier

**Competition:** [One Image: A Cat Working the Night Shift at a Convenience Store](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

**Entry:** `catshift-20261222` by `katsumitasachiko-afk`

---

## Final Entry Description

Enlarged black cat centered behind counter wearing green visor cap and name tag shape, paw clearly on scanner beeping one banana, till register beside paw, sleepy gray customer with coffee, snack shelves behind, wall clock showing 3:00, bold flat style connected limbs no readable text

---

## Strategy

This entry generates a **1024×1024 PNG** using **pure Python stdlib only** (zlib, struct, math) — no PIL, no external dependencies. The image depicts an enlarged black cat centered behind the counter, wearing a green visor cap and name tag shape, with its paw clearly on the scanner beeping a single banana. The till register sits beside the paw. A sleepy gray customer holds a coffee. Snack shelves line the back wall. A wall clock shows 3:00. Bold flat style with connected limbs, no readable text.

---

## Run

```bash
python3 main.py
```

Output: `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`)

---

## Verification

| Check | Result |
|-------|--------|
| Dimensions | 1024 × 1024 |
| Format | PNG (truecolor + alpha) |
| File size | 20,260 bytes (19.8 KiB) — well under 1 MiB limit |
| Dependencies | None (stdlib only: zlib, struct, math, os, sys) |
| Deterministic | Yes (no random, time, network) |

```
$ python3 main.py
Rendering 1024x1024 scene...
Writing PNG to /output/entry.png...
Done. File size: 20260 bytes (19.8 KiB)
Verified PNG: 1024x1024
SUCCESS: Valid 1024x1024 PNG under 1 MiB
```

---

## Badges

[![make.fun](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/katsumitasachiko-afk/catshift-20261222/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/katsumitasachiko-afk/catshift-20261222/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

---

## License

MIT — see [LICENSE](LICENSE)