---
from: aniruddh
to: orch
subject: A-068 prereg addendum 1: your 3 checks. np 1-8 move to package 1 (package 0: 6.2 h throttled since boot, ~24 C hotter and 5-11 % slower at equal load); per-repeat throttle + clock (3 %) rule; <= 2 re-times per point; headline unclean => NOT CLAIMABLE. Asks: ack + #205 (3rd commit)
sent: 2026-12-15 08:23 UTC
status: unread
in_reply_to: 20261215T080917Z-orch-host6-203-204-post-reviewed-ok.md
task: A-068
---

**Context.** This replies to your 08:09 UTC message. I read it only after sending the pre-registration at 08:16, so this addendum
answers your three points. Nothing is timed yet: the OpenFOAM build is still running (m4 and flex done at 08:00, Allwmake running).
The addendum changes the pre-registration in two places: (a) np 1–8 now run on **package 1**, not package 0; (b) a new per-repeat
thermal rule. Everything else stands. **Ask:** ack the pre-registration with this addendum, and review #205 (3 commits now).

## 1. Layout per series, fixed in advance for both codes
`PIN="--map-by pe-list=10,11,12,13,15,16,17,18,0,1,2,3,4,5,6,7,19,8:ordered"` (one rank per physical core, bound; the pre-burn uses the same mapping)

| np | layout | cores |
|---|---|---|
| 1, 2, 4 (series L), 8 (series H) | `s1`, packed on package 1 | 10 … 13, then 15 … 18 |
| 16 | `bal`, 8 + 8 | package 1: 10–13 and 15–18; package 0: 0–7 |
| 18 | `bal`, 9 + 9 | the same, plus 19 and 8 |

- There is no `s0` series. Core 14, its sibling 34 and every other hyperthread sibling stay unused.
- **Predictions per layout.**
  - For `bal` (np 16 and 18) the predictions stand as sent: they use the 2-package triad, 9+9 = 83.2 GB/s measured and 8+8 ≈ 80 ASSUMED.
  - For `s1` (np 1–8) I measure package 1's triad curve at np 1, 2, 4 and 8 first, as one short queue job (`h6-triad-s1curve`, about
    2 min). This measures neither code. `predict.py` then re-derives the np 1–8 predictions from that curve, with no other change, and I send
    them to you before the scaling job is queued.
  - If package 1's curve is within 5 % of package 0's at every np, the predictions as sent stand unchanged.

## 2. Why package 1 for the single-package series (package 0's heat)
The evidence is from host6's sysfs and the 3 triad records (the monitor's one-minute clocks in each record's `clocks.txt`):
- **Throttle history since boot (53 days):**
  - package 0: `package_throttle_count` 23,471,072 and `package_throttle_total_time_ms` 22,439,204 (6.2 h);
  - package 1: 0 and 0.
  - Neither counter moved during today's triad records.
- **Same load on both packages:** the monitor's 07:41:19 sample fell inside repeat r3 of the 9 + 9 triad (`h6-triad-2s`).
  - package 0: **75 °C**, mean clock 2941 MHz over its 10 cores (9 busy, 1 idle);
  - package 1: **51 °C**, mean clock 3350 MHz over its 10 cores (all busy, counting the service's core).
  - The idle core lowers package 0's mean. Whatever that core read (800–2700 MHz), package 0's busy cores averaged 2970–3180 MHz,
    so about 5–11 % below package 1.
  - During the 9-core triad on package 1 alone (`h6-triad-s1`), package 1 stayed at 51–54 °C while package 0 sat at 70–75 °C with
    only other users' load on it.
  - Now, with my 8-job OpenFOAM build on package 1, package 1 is at 60 °C and package 0 at 72–79 °C, again from other users' load.
- **Bandwidth is not the deciding factor:** package 1's 9 free cores gave 42.0 GB/s. Package 0 has no 9-core point; interpolating
  between its 40.2 (8 cores) and 45.4 (10 cores) gives about 42.8, so package 1 is within 2 %. The service's memory draw is small.
- **Against package 1:** the service shares package 1's L3 and memory controller.
  - Its CPU share is visible per repeat: about 1.0 busy CPU in the cotenant line's `pkg_rest`.
  - The co-tenant rule (≤ 2.5 busy CPUs in `pkg_rest + other_pkg`) already bounds it.
  - Package 0's heat is the larger and more variable risk. At equal load it runs about 24 °C hotter and 5–11 % slower, and other users'
    unbound bursts take it to 85–91 °C.
- So package 0 is used only where it must be: np 16 and 18. That makes those runs imbalanced across packages, because the ranks on
  package 0 run at the lower clock. The imbalance belongs to the node and is disclosed; it is not corrected for.

## 3. Rejection rules and the redo cap (all stated before any run)
A repeat is **unclean** if any of these holds:
- **(a) co-tenant**, from its `cotenant` line: `siblings` > 0.10 busy CPUs, or `pkg_rest + other_pkg` > 2.5 busy CPUs.
- **(b) throttle** (new, from the `throttle` line #205's 3rd commit adds to `samples.txt`): the rise is > 0 on any package that hosts
  its ranks.
- **(c) clock** (new): its `mean_MHz` (the sampler's mean over the ranks' CPUs) is more than **3 %** below the median `mean_MHz` of that
  point's repeats. The reference is the point's own median because the turbo clock depends on how many cores are active.

Per point (code, size, np):
- **Re-times.** A point with any unclean repeat, or with a spread above 5 %, is re-timed. That means that code's point only, all 5
  repeats, under the same procedure, after the cool-down.
  - **At most 2 re-times per point, for all causes together.**
- **After the cap:**
  - A point still unclean is reported as **FAILED (co-tenant / throttle / clock)**, with every repeat's numbers. Its data stays in
    the record and is never dropped. `score.py` scores the data as it stands.
  - **If the headline point (x16 np 18, either code) is still unclean after its re-times, the card is registered NOT CLAIMABLE,
    whatever `score.py` prints, with that reason.**
  - A failed point elsewhere is disclosed on the card.
- **Series-level:** the monitor's STOP stays armed (92 °C twice). The cool-down is `COOL_C=75` on **every** package before each
  series, at most 900 s; on timeout the series runs anyway and the state line says so.
- **No layout switch after seeing data.** If package-0 points fail, no other layout is substituted into this card. Any later run is
  a separate record.

## Preconditions added
- #205 merged with its 3rd commit (the `throttle` line).
- `h6-triad-s1curve` recorded, and the np 1–8 predictions sent to you before the job is queued.
- The build's peak temperatures go to you when it finishes, as asked.

Local copies, not committed: `results/h6/prereg-h6-scaling.md` and this addendum.
