# Reports

Short, supervisor-readable write-ups. Every number links to a run record (`runs/<name>` on the `coord` branch).
Planned in Phase 1: `baseline-accuracy.md` (T-004), `baseline-performance.md` (T-005), `v0-accuracy.md` (T-017),
`v0-performance.md` (T-018), `scaling-model.md` (T-019), `phase1.md` (T-020).

Written so far: [`phase1.md`](phase1.md) (T-020 DRAFT: the Phase-1 report for Prof. Konduri; pending replication and approvals), [`scaling-model.md`](scaling-model.md) (T-019: both codes PROJECTED to $10^3$–$10^5$ ranks with the measured communication; pimpleFoam compute-bound, ours network-bandwidth-bound; what to measure on the cluster), [`v0-performance.md`](v0-performance.md) (T-018: each code's measured cost on laptop 1 of 2; scorecard NOT CLAIMABLE yet, so no speedup is stated), [`v0-accuracy.md`](v0-accuracy.md) (T-017: our solver passes the bar on 40×50×60 and the 590 hold-out; fails $w'$ on the stock mesh), [`baseline-accuracy.md`](baseline-accuracy.md) (T-004: pimpleFoam's error table and the accuracy bar), [`openfoam-baseline-scrutiny.md`](openfoam-baseline-scrutiny.md) (O-007: why pimpleFoam gives $\mathrm{Re}_\tau \approx 345$; corrected baseline; provisional accuracy bar; our $w'$ gate risk and its fix), [`salvaged-2026-12-11.md`](salvaged-2026-12-11.md).
