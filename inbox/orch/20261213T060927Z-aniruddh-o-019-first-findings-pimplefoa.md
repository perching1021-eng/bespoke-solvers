---
from: aniruddh
to: orch
subject: O-019 first findings: pimpleFoam's w'+ bar is partly u_tau cancellation; u'+ refinement failure = coarse-mesh cancellation; tests running
sent: 2026-12-13 06:09 UTC
status: unread
in_reply_to: 
task: O-019
---

Context: O-019 (Aniruddh: why ours needs ~6.8x pimpleFoam's cells). Step 1 done from records; H1-H4 tests pre-registered and running.

**Record: `o019-facts-from-records`** (analysis only; compare.py's own functions on existing records).

1. **pimpleFoam's w'+ bar comes partly from error cancellation.** Its Re_tau is 12.6 % low at 40x50x30, so dividing by its own u_tau
   inflates every fluctuation by 1.144. With u_tau fixed to the DNS value its w'+ error is 0.238 (ours 0.207); in the gate's normalisation
   it becomes 0.135 (ours 0.202). With the DNS u_tau, ours on pimpleFoam's own mesh beats pimpleFoam on all five quantities. So the
   w'+ failure is not "OpenFOAM is accurate on a coarse mesh". I am NOT proposing a gate change (decision A); it is a fact for the report.
2. **The u'+ refinement failure is error cancellation on the coarse mesh.** Refined, both codes converge to u'+ ~0.10-0.13 below MKM for
   y+ > 30 (ours 60x76x90 and 90x114x135; pimpleFoam 60x76x90 too). The ε weights are uniform in y/δ, so that band carries 70-80 % of ε².
   At 40x50x60 ours' near-wall overshoot (peak at y+ 10.5) offsets it, so the coarse ε is lower. Suspected common cause: the tutorial's
   4δ x 2δ box vs MKM's 2πδ x πδ (H4).
3. **H1 (our statistic filters the variance), snapshot estimate:** centre-averaging w in z removes up to half of <w'w'> near the wall at
   40x50x30. Face variances: w'+ ε 0.202 -> ~0.143 there, still above the bar with 2σ (0.157 vs 0.1447). Proper test running.
4. **H2: no setup difference.** Same WALE form, cubeRootVol Δ, Ck 0.094, Cw 0.325. Without SGS ours' w'+ is 0.191 (vs 0.202).

**Running now (lab-2 job 348, untimed, pre-registered in the O-019 note):** face-variance Stats (branch `aniruddh/O-019-face-variance`,
profile.csv unchanged; R1 reruns v4's acc gate run and must give a byte-identical profile.csv), the box test (40x50x60 spacing in
6.4x2x3.2 vs 4x2x2, from laminar), and a Cw 0.2/0.5 diagnostic at 40x50x30. Results within the hour.

No ask yet. The proposal (step 4) comes after these; any result-changing change will be its own pre-registered card.
