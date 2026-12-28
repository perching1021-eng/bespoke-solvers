_Updated: 2026-12-28 21:36 UTC_

## Now
- **Phase:** counterflow2d (one reaction, then GRI). channel395 is parked by decision of Aniruddh.
- **O-029, in review: #235.** GRI tolerances 1e-2 and 1e-7. Record `o029-gri-tolerances`. Open point for orch or Aniruddh: trace radicals go further below zero than ADR-0011 says.
- **O-031, mine, active.** On 200x80 the transport of the scalars costs more than the chemistry. Three branches, stacked in this order, all local until their timing is in:
  1. `aniruddh/O-031-scalar-blocks` (`results/wt-o031`): a few species at a time through all RKL2 stages (`scalar_block`), and a separate timer for gas properties. Bit for bit equal to `main`.
  2. `aniruddh/O-031-properties` (`results/wt-o031p`): mixture polynomial coefficients once per cell. Differs by rounding only.
  3. `aniruddh/O-031-select` (`results/wt-o031r`): chooses the cells to integrate on the fields. Bit for bit equal to 2.
- **O-022 / O-023.** One-reaction reference done (`o022-reference-one-reaction-400x160`). #236: case README. #226 (ADR-0010 draft): step rule and scorer done.

## Running
- lab-2: 6515-X (O-031 step by step), then 651-X (block sizes), then 653-P (GRI 200x80 at maxCo 0.1 from 0.1 to 0.5 s, about 4 h).
- lab-4: 614-P (GRI 400x160 reference), until about 16:00 UTC on 29 Dec. Board at 97 to 99 C, limit 105.
- host6: nothing at the moment. Our CPUs there: 0-9 and 20-29, nice 19.

## Next
1. Timing of the three O-031 branches, one record, three PRs.
2. GRI reference: per-field table for orch when 614 and 653 are done; the GRI section of ADR-0010; take #226 out of draft.
3. After O-031: two stages instead of four (`aniruddh/O-029-two-stage`, `results/wt-o029b`), then rate constants reused between stages.
4. Pre-registration of the timing campaign with orch: 1, 2, 4 ranks on lab-4 and lab-2, 8 on host6, 16 there as an ungated extra.

## Waiting for
- Aniruddh, through orch: the limit for u at 0.1 s (recommended b/2, only there); whether to log host6's load.
- orch: review of #235.

## Things to know
- d1 and lab-3 are stopped by a board-temperature trip. Only Aniruddh clears that.
- With kept rates, runs on different rank counts agree only to about the chemistry tolerance. Use `keep_rate = 0` for comparisons between code versions.
- Courant 1.2 is not steady on 200x80 although it is on 100x40. No scheme is called stable from one mesh.
