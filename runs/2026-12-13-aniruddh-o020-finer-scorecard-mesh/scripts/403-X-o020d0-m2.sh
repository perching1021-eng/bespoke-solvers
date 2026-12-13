#!/usr/bin/env bash
# O-020 D0 realisation on lab-2 (run.noise 0.27, pre-registered) on main a674e2a: D0-395b (50x50x48) then D0-395r (75x76x72); see o020d0.inc. Untimed.
# Queued only if D1's verdict is "removed" or "reduced" (orch 15:49 UTC).
C1NOISE=0.27; C1OUT=o020d0-n027
. $HOME/bespoke-solvers/results/queue/o020d0.inc
conf_run D0-395b
conf_run D0-395r
