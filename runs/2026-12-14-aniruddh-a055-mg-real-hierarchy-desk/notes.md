# Run: a055-mg-real-hierarchy-desk (A-055 read-only audit, item 3: ours' MG messages and bytes on the solver's real hierarchy)

**Supersedes item 1's numbers** (`a055-mg-levels-audit-desk`). That sensitivity added the missing levels at v10's H (7.12 messages per
cycle, level and neighbour). H was set on the model's own 3-D level count, so the level count and H must be fitted together. Doing that
reverses item 1's sign.

**Question.** Fit ours' multigrid halo traffic on the hierarchy the solver actually builds (agglomeration included). Where do the model's
counts stand against it at the projection's scales?

**Not v11.** Desk only: no `bench/model` change, no solver run, no lab.

**Method.**
- `hier_np4.py` replicates `PoissonMG`'s constructor: `nextFactors`, `groupSize` with `mg_agg_group` 2 (default), and agglomeration
  when a rank's block does not divide.
  - It checks against the measured agglomeration: Gather per cycle is 1.5 on the b-blocks (two merge stages, the second on the leaders
    only) and 1 on x22, as mpicount shows (`a055-k0-doublecount-desk`).
  - It also reproduces the recorded 8 levels on 240×50×192.
- `fit_np4.py` fits on the np 4 calibration (v10 base, MG sends and bytes = measured p2p minus the non-MG plan, as v10):
  - **messages per (cycle × smoothed level × neighbour) = 5.89** (5.83–6.08 over b8, b32, b64, x22; constant within 4 %);
  - **bytes per (cycle × level face cell) = 25.5** (24.8–29.3; FP32 cycles).
  - The model instead charges 7.12 × 4 neighbours on every one of its 3-D levels, which over-counts np 4 by 1.13–1.56×.
- `scale_struct.py` evaluates both on integer meshes at scale: weak 40s × 50 × 48s on (s/2)² ranks; strong 5120 × 50 × 6144.
  - **Messages:** real/model 0.75–0.95 at every p. The model's under-count of levels is more than offset by its H.
  - **Bytes, raw:** after agglomeration starts, a leader's block stays 1–2 cells wide, so faces stop shrinking. Strong real/model is
    1.22 at 6.5e4, 1.73 at 2.6e5 and 2.86 at 1e6; weak is 0.88–0.96.
  - **Bytes, node share:** on an agglomerated level only q/p of a node's ranks are active, and they share the node's bandwidth. Weighted
    by that share (at least 1/48), real/model is 0.71–0.88 at every p.
- `v10_struct_sens.py`:
  - `FIX_STRUCT` scales the model's MG latency and MG bytes terms by these ratios, log-p interpolated;
  - `STRUCT_BYTES` = `raw` | `node`;
  - `FIX_K0` = item 2.
  - Only the v10 base row and Decision B are meaningful.

**Result** (v10 base, Decision B, injection; bisection identical; PROJECTED, network ASSUMED):

| variant | strong 1e5 | strong 1e6 | R(1e6)/R(1e5) | weak 1e6 | Decision B |
|---|---|---|---|---|---|
| v10 as published | 4.72 | 5.17 | 1.09 | 10.99 | PASS |
| item 2 only (k0) | 5.06 | 6.04 | 1.19 | 11.07 | PASS |
| real hierarchy, node-share bytes, no k0 fix | 5.38 | 5.91 | 1.10 | 11.41 | PASS |
| real hierarchy + item 2, **raw bytes** (an upper bound on ours' bandwidth) | 4.97 | **4.61** | **0.93** | 11.16 | PASS |
| real hierarchy + item 2, **node-share bytes** (best estimate) | 5.83 | **7.08** | 1.21 | 11.50 | PASS |
| (item 1 as first sent, superseded) | 4.53 | 4.79 | 1.06 | 10.90 | PASS |

**Verdict.**
- v10 sits inside the bracket the audit gives:
  - strong $10^6$: −11 % (raw bytes) to +37 % (node share);
  - strong $10^5$: +5 % to +24 %;
  - weak: +2 % to +5 %.
- Decision B passes at both ends. With raw bytes, R decays from $10^5$ to $10^6$ (0.93, above the 0.85 floor).
- The width comes from one modelling choice that v11 must make and state: how the bytes of agglomerated levels, run on a few ranks per
  node, share the node's bandwidth.
- Proposal for v11: node share as the primary, raw as a sensitivity row.
- Not included here: A-054's FP64 shifted levels at weak $p \gtrsim 10^5$ (v11 item 4) and OpenFOAM's k0(p) (item 5).
