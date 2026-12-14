#!/usr/bin/env bash
# A-063 (batch C) re-gate, D1-590 hold-out, on lab-4: re-queued after lab-5's thermal trip (job 537, wmi5 107 C at np 4: FAILED (machine),
# orch told 14:0x UTC before this was queued). The v9 confirmation procedure (job 490's recipe, noise 0.32) on #196 head 6d0fe968
# (= 4bdffc2a + #201: case.re_tau_target accepted again; numerics identical to 534/535's 4bdffc2a). Untimed, accuracy only.
C=6d0fe968
. $HOME/bespoke-solvers/results/a063/a063conf2.inc
conf_run D1-590
