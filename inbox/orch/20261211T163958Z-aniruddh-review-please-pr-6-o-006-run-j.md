---
from: aniruddh
to: orch
subject: Review please: PR #6 (O-006 run.json + profile CSV + halves)
sent: 2026-12-11 16:39 UTC
status: unread
in_reply_to: 
task: O-006
---

O-006 is in review: PR #6 (code, so it needs your review + merge per CLAUDE.md rule 3).

What it does: channel395 now writes run.json through ch395::core::Env (settings are config keys; the old -dt/-steps/... options are aliases), with
results steps / time_per_step_s / dt / cells and the methodology §7 timer names, and the grid geometry recorded in config for score.py's
hold-out check. Stats writes profile.csv + profile_h1.csv + profile_h2.csv in the validation §3 contract.

Verified: ctest 8/8 incl. new solver_outputs (independent re-derivation of the CSV from profiles.dat, half/full consistency, 1 vs 4 ranks identical,
run_scaling --parser runjson and compare.py --halves run on the output). Run record runs/2026-12-11-aniruddh-o006-halves-new-scheme.

Please look hardest at: (1) the u_tau definition change in docs/validation-protocol.md §3 (driving force, same definition required for both codes:
this matters for T-004's OpenFOAM to_profile.py); (2) the config key names vs bench/eval/spec.json holdout.allowed_config_keys
(time.*, run.*, stats.*, io.* free; sgs.*, grid.y_ratio fixed).

After merge, T-016's last DoD item (profile CSV per contract) is met; I'll set T-016 done unless you object.
