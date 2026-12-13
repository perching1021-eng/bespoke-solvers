# O-017 projection v10: v9 with the 13 Dec network-stack items (PROJECTED, network ASSUMED; O-002 open)

**Question.** After tonight's items (orch's overnight plan, 13:27 UTC), what is pimpleFoam / ours cost per unit simulated time at
$p = 10^3$–$10^6$, strong (1e9 pimpleFoam cells) and weak (4 boxes per rank)? The method is "done the same way as v9": decision B's 8 cells, the compute-only ratio, and counts vs mpicount.

**Method: v9 unchanged except the inputs below** (`v10proj.py`; v9's `run()`, the model `results/wt-model` 20bd4ce, spans, exposure 1.137,
pimpleFoam's calibration and dt 0.2, the networks, decision B):
1. **Calibration.** Ours' compute is re-measured with v9's recipe on the current code: lab-2 job 385, record
   **`o017-v10-calib-lab-12900k-2`**. Three binaries ran interleaved:
   - main d5b3e50 = **v10 base**: A-039 stage 1 merged; A-038 is the identity on one node;
   - A-042 = option row;
   - A-041 = option row.
2. **Multigrid messaging (counts vs mpicount).** The measured multigrid sends and bytes per rank per step are each record's p2p sends minus the non-multigrid halo plan, which is exact since O-004.
   - v9's H = 8 is scaled by each variant's ratio to v9's own records (job 354), median over the 9 blocks.
   - The model charges one H for messages and bytes. v10 shows the exact split: latency at the sends H, bytes at the bytes H. It is a script-local wrapper of `geometry.step`, the same as the optional `halo_msgs` of PR #143.
   - v10 also shows the pure-model bracket: H from the sends ratio for both, and H from the bytes ratio for both.
3. **A-042's 3 fewer all-reduces** enter through its calibration's measured collectives (25 → 22 per step), like every collective in v9.

**Self-check.** The script reproduces v9's published rows from v9's calibration with H 8: max relative difference 0.

## Counts vs mpicount (np 4, 2x1x2, per rank per step)
| variant | multigrid sends vs v9 (median, range over 9 blocks) | multigrid bytes vs v9 | collectives per step | H msgs / H bytes |
|---|---|---|---|---|
| v9 (v7 binary, job 354) | 1 | 1 | 25 (x22: 19) | 8 / 8 |
| **base** (A-039 stage 1) | **0.890** (0.880–0.910) | **0.865** (0.860–0.888) | 25 (19) | 7.12 / 6.92 |
| A-042 | 0.890 | 0.865 | **22 (16)** | 7.12 / 6.92 |
| A-041 | **0.640** (0.590–0.726) | **1.001** (0.971–1.144) | 25 (19) | 5.12 / 8.01 |

- A-039 stage 1 removes 11 % of multigrid sends and 13.5 % of its bytes on these blocks. That is consistent with its record (x16 np 8: −10.1 % of all p2p messages, −9–10 % of halo bytes).
- A-041 removes a further 28 % of multigrid sends (0.640 / 0.890) but adds 16 % multigrid bytes (1.001 / 0.865).
- **The model's absolute multigrid counts are conservative.** On v9's records the model's formula gives 1.1–2.5× the measured multigrid sends and 1.07–1.34× the bytes (`counts.py`). Its generic `levels` term does not know that our grids stop coarsening where a block has odd factors.
  - v10 keeps the formula and scales H only by measured on/off ratios, so it stays as conservative as v9.
  - The same over-count inflates A-041's projected latency saving.

## Result (ratio pimpleFoam / ours; c, b, l = ours' dominant term: compute, bandwidth, latency)
| row | kind | 1e3 | 3e3 | 1e4 | 3e4 | 1e5 | 3e5 | 1e6 |
|---|---|---|---|---|---|---|---|---|
| v9 (as published) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v10: recalibration only (H 8) | strong | 12.46 | 11.08 | 7.01 | 6.28 | 4.37 | 4.31 | 4.77 |
| **v10 base** | strong | **12.73** | **11.45** | **7.38** | **6.73** | **4.72** | **4.68** | **5.17** |
| option A-042 | strong | 12.73 | 11.46 | 7.38 | 6.75 | 4.77 | 4.75 | 5.28 |
| option A-041 | strong | 12.39 | 11.10 | 7.09 | 6.53 | 4.68 | 4.90 | 5.63 |
| v9 (as published) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |
| v10: recalibration only (H 8) | weak | 10.63 | 10.64 | 10.62 | 10.62 | 10.59 | 10.58 | 10.58 |
| **v10 base** | weak | **11.04** | **11.05** | **11.03** | **11.03** | **11.00** | **10.99** | **10.99** |
| option A-042 | weak | 11.05 | 11.06 | 11.03 | 11.04 | 11.01 | 11.00 | 11.00 |
| option A-041 | weak | 10.67 | 10.68 | 10.67 | 10.67 | 10.65 | 10.65 | 10.65 |

Full tables: `proj.md`. They include the pure-model bracket rows; the exact split lies inside the bracket for base and A-041 alike.

- **Base (A-039 stage 1) vs v9:** weak +3.4 % (10.63 → 10.99 at 1e6); strong +8 % at 1e5–1e6 (4.38 → 4.72, 4.77 → 5.17).
  - The recalibration alone moves v9 by −0.5 %, within the calibration's spread. The rest is A-039's fewer multigrid messages and bytes.
  - At weak 1e3 the ASSUMED network's bandwidth term falls from 46.5 to 41.8 ms per step.
- **A-042 (opt-in):** +0.1 % weak, +1 % at strong 1e5 and +2 % at 1e6 (three fewer all-reduces, each $\lceil\log_2 p\rceil\,\alpha$). It is small but never negative, which supports default-on once Aniruddh decides C1.
- **A-041 (opt-in):** **a loss at every weak point (−3.4 %) and at strong p ≤ 1e5** (−2.7 % at 1e3, −0.8 % at 1e5). It is a gain only at 3e5 (+4.7 %) and 1e6 (+8.9 %), where ours is latency-bound.
  - It costs +1.4 % compute at large blocks and +12–22 % at small blocks (the ring), plus +16 % multigrid bytes.
  - With the model's message over-count, even that crossover is optimistic. **Recommendation: keep it off for the $10^3$–$10^5$ target** (CLAUDE.md rule 10). Merge it as an opt-in for very large strong-scaling runs, or close #142: orch's call.
- **A-038 (node placement) is not in v10.** The model charges every halo byte to the network, with no on-node fraction for either code. Its measured effect is off-node messages 28 vs 98 of 192 at 48 ranks per node (ASSUMED). Charging that fairly needs a model input applied to both codes (future, protected).

**Decision B on the v10 base: PASS in all 8 cells** (injection and bisection × strong and weak):
- strong: R(1e6) 5.17, R(1e6)/R(1e5) 1.09;
- weak: R(1e6) 10.99, ratio 1.00.

The bisection rows equal the injection rows, as in v9 (halo-only codes).

**Sensitivity (base, as v9):**
- At exposure 1.108 (measured on 40x50x48), 1.084 and 1.224, strong 1e5–1e6 moves by at most 5 % and weak by at most 0.5 %.
- At the 2.0 stress: strong 3.73 / 3.33 / 3.40 at 1e5 / 3e5 / 1e6, weak 10.55–10.72. R(1e6)/R(1e5) under stress is 0.91 strong and 1.00 weak, for information only, outside the rule.

**Compute-only ratio (weak, 1e3):** 15.13 for v10 base, against v9's 15.25 (computed the same way; v9's note rounded it to 15.3).
- Ours' compute is 87.9 vs 87.2 ms per step (recalibration, +0.8 %); pimpleFoam's is 937.3 ms.
- v7's card measured 15.39× / 15.93× at this block. The gap down to 11.0× is the ASSUMED network.

| weak 1e3, ms per step | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 5.9 | 5.4 | 17.8 |
| bandwidth (ASSUMED) | 46.5 | 41.8 | 96.1 |
| total | 139.7 | 135.1 | 1051.3 |

**Observation (inherited, unchanged).** v9's `run()` passes the multigrid span as `cost_factor` with `poisson_frac` 0, so the spans (strong up to 1.087 at 1e6) do not change compute. v10 keeps this to stay "the same way as v9".
- With `poisson_frac` 0.275 (mg_measured), compute at strong 1e6 would rise by 2.4 %. That compute is 4 % of ours' step there, so the ratio would move by about 0.1 %.
- Flagged for orch; no change made.

**Caveats.**
- PROJECTED, network ASSUMED (O-002).
- The calibration is one machine (lab-2), as in v9.
- The A-041 and A-042 rows use opt-in keys that are not the default.
- The scorecard mesh's B.3b robustness (2 of 3 realisations) is a separate open question with Aniruddh; v10 projects whatever mesh v7 uses.

Files: `v10proj.py`, `counts.py`, `proj.md`, `proj.json`, `notes.md`. Run from the repo root with the model worktree at 20bd4ce and the v9 inputs (`results/v8comm`, `results/v9cal-m2`, `results/o017proj-v8/mg_measured.json`, `results/a037/v9_span.json`, exposure files).
