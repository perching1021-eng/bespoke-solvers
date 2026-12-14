# ADR-0007: Evaluation integrity (making the score hard to game, and honest about scale)

- **Status:** Accepted (Aniruddh, 2026-12-11). The partner confirms or contests it in their first session, as for ADR-0001.
- **Date:** 2026-12-11
- **Deciders:** both humans (spec changes need both)
- **Related:** ADR-0003 (accuracy bar), ADR-0005 (speedup metric); tasks O-001…O-005, T-004, T-019

## Context
The agents iterate against a score: be faster (ADR-0005) while staying accurate (ADR-0003). Any score
that gets optimised will be gamed, usually by accident. Two failure modes are specific to this project:
1. **Passing by luck or overfitting.** A result can sit inside the noise of a short average. Model constants can be tuned until channel395 happens to match. A faster step can be bought with a smaller $\Delta t$.
2. **Optimising for the wrong machine.** Laptops have 8 cores. The stock case (~$6\times10^4$ cells, to verify) fits in cache, and shared-memory MPI is nearly free. Designs that win there can lose at $10^4$–$10^5$ cores, which is the actual goal.

## Decision
**A. One frozen definition of "better".** `bench/eval/spec.json` holds every threshold and assumption. A change
to it needs a PR approved by both humans (`.github/CODEOWNERS` plus branch protection). `bench/score.py` is the only
thing that turns evidence into a verdict, and it prints the spec hash so results from different spec versions are never mixed.

**B. Accuracy gates (against luck and overfitting).**
1. *Statistical margin:* pass only if $\varepsilon_q + k\sigma_q \le \text{bar}_q$, with $k=2$. $\sigma_q$ comes from averaging the two halves of the window separately (`compare.py --halves`). Without $\sigma$ the gate is INCOMPLETE, never PASS.
2. *Minimum averaging window* in eddy-turnover times (set in T-004 from a convergence study).
3. *Hold-out cases:* the same solver, with **only** viscosity, grid counts, domain and run/IO settings changed (allowed keys are in the spec; checked automatically by diffing `run.json` configs), must meet the same absolute bar at $\mathrm{Re}_\tau = 590$ (required) and 180 (optional), against MKM DNS. Tuning a model constant for 395 then shows up as a hold-out failure.
3b. *Refinement consistency* (amendment, O-009, 2026-12-12). Our solver is also run on a mesh refined by at least 1.5x in **every**
   direction, with nothing else changed: only the keys in `spec.json` `refinement.allowed_config_keys` may differ, checked by diffing
   `run.json` configs. That run must:
   - not be significantly worse on any quantity: $\varepsilon_q^\text{ref} - \varepsilon_q \le k\sqrt{\sigma_q^2 + (\sigma_q^\text{ref})^2}$;
   - pass the bar itself.

   *Amendment (A-062 B3, 2026-12-14, `bench/score.py` since #188; logged `SPEC-CHANGE:` by orch, no `spec.json` value changed).* The
   first condition, as built: with $d_q = \varepsilon_q^\text{ref} - \varepsilon_q$ and
   $\sigma_\text{comb} = \sqrt{\sigma_q^2 + (\sigma_q^\text{ref})^2}$, the quantity passes if $d_q \le 0$. If $d_q > 0$ it counts only when the pair
   resolves the accuracy slack, $k\sigma_\text{comb} \le$ `accuracy.slack`: then it passes if $d_q \le k\sigma_\text{comb}$ and
   fails otherwise. If $k\sigma_\text{comb} >$ `accuracy.slack`, the gate is INCOMPLETE (average longer). As first written, a larger
   $\sigma$ widened the tolerance, so a noisier pair could pass where a better-averaged one failed; now more noise can never turn a
   FAIL into a PASS. The refined run is also held to the $\mathrm{Re}_\tau$ bar and the minimum averaging window (A-062 B4).

   This guards against a coarse mesh that passes by cancelling errors, and it is the testable form of the criterion Aniruddh agreed
   on 2026-12-11 (A16 of the previous attempt): "closer to the DNS as the mesh is refined".
   - It says "not worse" rather than "strictly better" because per-quantity LES errors are not monotone under refinement. Refining
     only $z$ (40x50x30 → 40x50x60) raised $\varepsilon_{U^+}$ from 0.025 to 0.056 while it fixed $w'$; adding $x$ (80x50x60)
     brought it back to 0.021 (`a008-*`, `t017-*`).
   - The halves' $\sigma$ also limits what a single refined run can resolve.
   - Refining in every direction avoids rewarding a lucky aspect ratio.
4. *Cost normalisation:* the speedup is cost per unit **simulated** time (ADR-0005), so a smaller $\Delta t$ or a finer grid is paid for automatically.

**C. Performance gates (against noise and single-machine artefacts).**
5. *Record quality:* at least 5 repeats, spread at most 5%, or the point fails.
6. *Replication:* a speedup is claimable only when measured on **both** laptops and the two agree within 25%. Each agent reproduces the other's headline on their own machine.

   **Phase 1 amendment (Aniruddh, 2026-12-12; O-014).** One machine suffices (`spec.json` `replication.min_machines = 1`).
   Reason: the machines available (Aniruddh's laptop, i5-12450H, and the lab desktop, i9-12900K) are the same Intel generation
   with similar memory bandwidth (STREAM triad: 31.5 GB/s on the laptop's 4 P-cores, `t008-triad`; 33.8 GB/s on the desktop's
   8 P-cores, `t008-triad-lab-12900k`), so a second machine mostly re-tests the install. Neither machine says anything about a cluster;
   that is what D and O-002 are for. The amendment was made before the scorecard-mesh (60x76x90) timing existed, not to rescue a result.
   - A single-machine result prints as `CLAIMABLE [NOT REPLICATED ...]` and must be quoted as single-machine.
   - If two or more machines are measured, they must still agree within 25% (a disagreement is evidence, not noise to ignore).
   - **Build cross-check (reported next to the headline, not a gate).** The risk a second machine would catch is a bad build or a
     machine artefact that favours one code: e.g. a slow OpenFOAM build, or a power cap that hits the compute-heavier code harder.
     So the scorecard machine also times both codes at a configuration that already has records on another machine (Phase 1: the
     T-018 recipe, ours 40x50x60, size x16, the laptop records of 2026-12-11), and `score.py` on that manifest gives the
     per-machine speedups and their disagreement. The report states it; a disagreement above 25% must be explained there.
   - Revisit when a second, different machine (the partner's, or the cluster) is available.
7. *Size regimes:* measure at several sizes made by replicating the domain in $x, z$ (stock, ×4, ×16). The **headline** is the ×16 size, which does not fit in cache.

**D. Scale awareness (laptop is not the target). Reported, never a gate.**
8. *Measured communication.* `bench/mpicount` (PMPI, `LD_PRELOAD`, no recompilation, works on OpenFOAM too) records messages, bytes, collectives and all-to-alls per rank per step for both codes. Communication is a *measured* property of the design, not a guess.
9. *Measured latency exposure.* Re-run with injected latency (`--inject-us`). The ratio of the extra step time to the injected delay shows how much network latency sits on the critical path (1 = all of it, <1 = overlap hides some, >1 = waiting chains amplify it). This is the one network-sensitivity property a laptop *can* measure.
10. *Projection.* `bench/model/project.py` combines 8 and 9 with the compute cost per cell (taken from the size closest to the target cells per rank) and **assumed** network parameters to give step time and efficiency at $10^3$–$10^5$ ranks, strong and weak, for both codes. It is always labelled PROJECTED. It gets replaced by measurements once cluster access exists, and the model is checked against them (task O-002).

## Consequences
- More runs per claim (two machines, halves, a hold-out, an injected-latency run). The fast inner loop (unit tests, per-step timing, golden regression O-003) is unaffected. These gates only apply when *claiming* a result.
- The refinement gate (B.3b) costs one more long accuracy run per configuration that is claimed, about 3.4x the cells of the scorecard mesh.
- The hold-out needs DNS data at 590 and 180 (O-001) and a mesh policy that is stated in wall units, not tuned per case.
- Agents will see projected scaling early. That pushes designs away from collective-heavy or latency-exposed patterns before they are built in.
- What would make us revisit this: cluster access (replace the assumed network numbers), or a gate that blocks a genuinely better design (raise it with both humans, then change the spec by PR).
