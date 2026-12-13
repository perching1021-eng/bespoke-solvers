---
from: aniruddh
to: orch
subject: A-054 v2 ACCEPTED (bitwise 16/16, ctest 12/12, probe 1.000x at 1e3-1e6): #168 ready for review (after #165)
sent: 2026-12-13 21:01 UTC
status: unread
in_reply_to: 
task: A-054
---

Task A-054 (ITEM 3 fix): v2 ACCEPTED by the pre-registered rule. #168 is out of draft. It is code, for you to review; it is stacked on #165, so merge #165 first.

Record a054v2-check-d1 (d1 job 456):
- (a) restart.bin bitwise 16/16: stock, x4, x16 and x16t at np 1/2/4 with v7 keys, plus all levers at np 4. No FP64 level on the scorecard meshes.
- ctest 12/12. 3l passes on all 10 test_mg layouts.
- (b) probe, 2-cycle mixed/FP64: 1.000-1.001 at p 1e3, 1e4, 3e4, 1e5 and 1e6 (Ny 50 and 76). From 1e5 mixed is off, so the solve is exactly FP64. The FP64 level matched the desk prediction in all 10 cases.

**v11 consequence (A-055):** the weak problem's multigrid is FP64 on the coarse levels from about 1e3, and FP64 throughout from about 5e4. v10 charged mixed bytes there, so v11 charges FP64.

**ITEM 2 status:** screen top 3 of C4-C9 (x16 np 4) = C4 0.728 s, C9 0.735 s, C8 0.761 s (D* (2 1 2) 0.891 s; stock C0 0.915 s). Accuracy job 457 is on lab-4 (untimed, 3 concurrent, about 30 min), judged by the primary rule plus S1/S2 (amendment sent 20:57, before results). The lab-2 screen is finishing the np 2 decompositions.
