# Run: item2-tunedOF-projection-desk (external review ITEM 2: what tuned OpenFOAM does to the at-scale projection; DESK bracket, before v11)

**Question.** v10's at-scale projection (`o017-layout-projection-v10`) charges pimpleFoam as the stock tutorial. How far would hygiene
(ITEM 1) and the ITEM 2 tuned configs move pimpleFoam / ours at $p = 10^3$–$10^6$, before v11 (A-055) re-projects properly?

**Method** (`s1desk.py`, desk only, nothing run). v10's pimpleFoam step is split into t_comp + t_lat + t_bw, with the network ASSUMED
(O-002 open). Ours is unchanged. Per config:
- compute × hygiene 0.954, the ITEM 1 paired factor (`item1-ofhyg-retime-d1`);
- compute × the config's x16 np 4 step ratio to D* (`item2-oftuned-screen-m2`: C4 0.728/0.891, C8 0.761/0.891). D*'s np 4 decomposition
  gain is not carried to scale, because the model's OpenFOAM decomposition is already compact blocks;
- latency: the bracket's lower end scales all of t_lat by the config's Allreduce ratio to stock (`item2-oftuned-mpicount-d1`: C4
  99.5/413, C8 435/413, D* 417/413). The upper end leaves t_lat unchanged.
- t_bw is unchanged. Fewer GAMG iterations also cut halo bytes, so C4's true value can lie a little below its lower end.

**Result** (`s1desk.md`):
- **Weak (4 boxes per rank):** pimpleFoam's latency share is 2–3 %, so only compute moves. v10 11.0 → hygiene / D* **10.5–10.6** →
  C4 (S1) **8.6–8.9** → C8 (S2) **9.2**.
- **Strong (1e9 cells):** at $p \le 10^4$ compute dominates (C4 about −18 %). At $10^5$–$10^6$ pimpleFoam's latency share is 44–84 %,
  so the bracket widens for C4: v10 4.72 / 5.17 → C4 **2.9–4.4 / 1.8–5.1**. D* and C8 barely move, because their Allreduce counts equal
  stock's.
- In every cell, even C4's lower end, ours stays cheaper (ratio > 1).

**What it means.**
- The primary tuned baseline (D*) changes the projection only by hygiene's −4.6 %.
- S1 (C4) matters most at strong $p \ge 10^5$, where pimpleFoam's ~4× fewer reductions count.
- v11 (A-055) should project against D* and C4 with the measured collectives, rather than this bracket (note on A-055, 21:42 UTC).

**Not claimed.** A bracket on a projection with an ASSUMED network, not a measurement.
