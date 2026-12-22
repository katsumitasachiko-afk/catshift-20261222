# RESEARCH.md

## 1. Requirements & Gate (verbatim from brief)

**Image Specification:**
- One square 1024×1024 picture (PNG or JPEG)
- Maximum 1 MiB (1,048,576 bytes)
- Written to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`)

**Gate Checker:**
- Validates: whole PNG/JPEG, ≤1 MiB, exactly 1024×1024 pixels
- Invalid entries: never judged, rank below all judged entries, take no prize

**Program Requirements:**
- `main.py` (Python 3) or `main.ts` (TypeScript)
- Pure stdlib only — **NO PIL/Pillow, NO external dependencies**
- Deterministic, no network, no random, no time
- Uses zlib, struct, math for PNG generation

**Submission Rules:**
- Force_Last: latest entry before deadline counts (unless earlier picked as final)
- Quota: 5 submissions per entrant per UTC day
- Repo must be public, created after competition opening, OSI license
- README with exactly 3 linked make.fun badges (never shields.io)
- `.makefun/owner.json` with wallet `4cPRiz9KCt4AzcyasNLwL8C6kvkQN2dehb6U4pp6xLer`

---

## 2. Rank / Field Analysis

**Field at fetch (~08:05 WIB 22 Dec 2026):**
- Submission count: **1,009**
- Rival titles visible: **734**
- Blind rounds: 3 rounds scheduled, 0 judged so far
- Rival contents/scores **withheld** in blind rounds — cannot read winner images

**Title Saturation Clusters (from brief):**
| Word | Count |
|------|-------|
| shift | 330 |
| night | 271 |
| the | 268 |
| cat | 170 |
| miso | 109 |
| mochi | 100 |
| cashier | 82 |
| till | 58 |
| paw | 45 |
| scanner | 45 |
| third | 40 |
| next | 38 |
| tuna | 32 |
| working | 25 |
| store | 25 |
| has | 25 |
| sleepy | 25 |
| for | 23 |
| coffee | 22 |

**Winner Pattern Inferred (blind — honest note):**
- Titles cluster heavily around "Night Shift", "Miso", "Mochi", "Third Shift", "Paw on Scanner"
- Comic detail saturation: "paw on scanner" (45), "sleepy customer" (25), "tuna" (32), "coffee" (22)
- Winning entries likely: single clear joke, uncluttered, strong character charm, tired-professional cat
- **Cannot claim reading rival contents** — blind rounds withhold images/scores

---

## 3. Rules Summary (Binding)

**Gate:** PNG/JPEG, ≤1 MiB, 1024×1024 → Valid=1/0

**Pairwise Judge:**
- Model: `z-ai/glm-5.3-flash` on OpenRouter, superbot, reasoning effort high
- Margin 1–5 per call (1=by a hair, 5=overwhelmingly)
- Each pairing judged twice (A/B and B/A), no label advantage
- Score per call: winner gets 0.5 + margin/10 (0.6–1.0), loser gets rest
- Game score = mean of two calls

**Heats:**
- Development: each valid entry vs 4 anchors + 4 rungs (house images), 12 games (24 calls)
- Final: top 500 on dev board + unrated entries → 3 Swiss rounds + playoff (top 12)
- Final heat judges afresh — no dev games count

**Ranking:**
- Bradley-Terry fit over final heat games → Judge win rate (higher better)
- Playoff finalists rank above all others
- Tie-break: playoff head-to-head → smaller file size → earlier receipt
- Statistical tie (overlapping 90% intervals) displayed, never moves place

**Determinism:**
- Judge verdicts recorded once, not re-asked
- Same pair may get different verdict if re-asked (temperature not fixed)
- Entry program must be deterministic (no random/time/network)

---

## 4. Judging/Scoring Criteria (Verbatim Priority Order)

> **You are a sharp-eyed picture judge for a late-night convenience-store comedy bounty...**
>
> **Weigh them on these, most important first:**
>
> 1. **On-subject:** A square picture that fails to show a cat working the night shift as a convenience-store cashier, with the cat, checkout counter or till, and store setting clearly visible, loses to any on-subject picture.
> 2. **Character charm:** the cat's expression, body language, and design make it endearing and full of personality.
> 3. **Comedic timing:** the joke lands at a single glance, with the cat acting like a tired professional who has done this job for years.
> 4. **Visual clarity:** the cat, checkout counter or till, and convenience-store setting are immediately legible in an uncluttered composition.
> 5. **One concrete comic detail:** such as a tiny uniform or name tag, a paw on the scanner, a sleepy customer, or a barcode it cannot reach, sharpens the single joke.
>
> Family-friendly only; text-heavy posters, captioned memes, collages rank low. Busyness for its own sake does not count.
>
> Two pictures are rarely equally on-subject, charming, funny, and visually clear. Go through the criteria in order, find the first one where they differ, and let that decide unless a later one differs by much more.

---

## 5. Candidates (≥6) Scored vs Criteria

| # | Concept | C1 On-Subject | C2 Charm | C3 Timing | C4 Clarity | C5 Detail | Editorial Risk | Technical Risk |
|---|---------|---------------|----------|-----------|------------|-----------|----------------|----------------|
| 1 | **Tiny tabby in oversized cap, paw on scanner beeping single banana, sleepy raccoon customer, snack shelves, 3:00 wall clock** | ✅ Clear cat+counter+store | ✅ Oversized cap, tired squint | ✅ "Been doing this years" posture | ✅ Uncluttered, bold shapes | ✅ Paw on scanner + banana | Low — fresh combo | Medium — scanner beam |
| 2 | Calico "Manager", name tag shape, paw hovering unreachable barcode on tall milk carton, customer yawning | ✅ | ✅ Name tag shape, ear tilt | ✅ Professional resignation | ✅ Vertical composition | ✅ Unreachable barcode | Medium — barcode readability at thumb | Low |
| 3 | Tuxedo cat, tiny bow tie, scanning fish can, customer holding coffee, clock 3:00, shelves behind | ✅ | ✅ Bow tie charm | ✅ Deadpan fish scan | ✅ Clean | ✅ Fish can + coffee | High — "fish" saturated (32) | Low |
| 4 | Orange cat, coffee stain on apron, scanner beeping, customer asleep on counter, receipt scrolling | ✅ | ✅ Coffee stain detail | ✅ Customer asleep = timing | ✅ Horizontal layout | ✅ Asleep customer (25) | Medium — asleep customer common | Medium — receipt scroll |
| 5 | Grey cat, paw on scanner, single glowing barcode line, customer is a ghost, "Employee of Month" photo | ✅ | ✅ Ghost customer charm | ✅ Supernatural twist | ❌ Busy — ghost + photo | ✅ Paw on scanner | High — off-beat, may fail C1 | High — ghost readability |
| 6 | White cat, tiny headset, scanning instant ramen, customer rubbing eyes, steam rising, clock 3AM | ✅ | ✅ Headset = pro | ✅ Ramen + steam = 3am | ✅ Steam adds depth | ✅ Ramen + steam | Medium — ramen common | Medium — steam rendering |
| 7 | **Black cat, green visor cap, name-tag shape (no text), paw on scanner beeping ONE BANANA, sleepy customer (raccoon), wall clock hands at 3, snack shelves** | ✅✅ | ✅✅ Visor + tired eyes | ✅✅ Single banana = perfect joke | ✅✅ Bold flat shapes | ✅✅ Paw on scanner + banana | **Lowest — unique animal customer, single item** | **Low — simple geometry** |

### Selected Candidate: **#7 — Black cat, green visor, name-tag shape, paw scanning single banana, sleepy raccoon customer, 3:00 clock**

3-word angle: black cat visor

Saturated cluster avoided: miso (109), mochi (100), tuna (32), coffee (22), paw (45), scanner (45), third (40)

Criterion 1: A square picture that fails to show a cat working the night shift as a convenience-store cashier, with the cat, checkout counter or till, and store setting clearly visible, loses to any on-subject picture. -> "black cat centered behind counter wearing green visor cap"

Criterion 2: Character charm: the cat's expression, body language, and design make it endearing and full of personality. -> "paw clearly on scanner beeping one banana"
