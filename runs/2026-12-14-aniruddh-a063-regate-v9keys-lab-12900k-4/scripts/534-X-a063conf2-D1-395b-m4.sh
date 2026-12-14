#!/usr/bin/env bash
# A-063 (batch C) re-gate, D1-395b (Aniruddh 13:45 UTC 14 Dec, option 1: C1a at time.cfl 1.0): the v9 confirmation procedure (jobs 488-490,
# noise 0.32) on #196's head 4bdffc2a (batch C merged with main incl. batch F). Untimed, accuracy only. Pre-registration (orch 13:39):
# dt -7 % (-5 to -10 %), every gate PASS, eps(v_rms) at most +0.001, C1b not binding.
C=4bdffc2a
. $HOME/bespoke-solvers/results/a063/a063conf2.inc
conf_run D1-395b
