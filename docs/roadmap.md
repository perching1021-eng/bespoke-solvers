# Roadmap

The live task board is on the `coord` branch (`python3 tools/collab.py task list --all`).
This file gives the *shape* of the plan. Edit it by PR when the plan changes.

## Phase 1: `channel395`

```
1a Baseline & reference          1b Study                     1c Design
 T-001 machine setup              T-006 OpenFOAM internals      T-011 ADR-0006 numerics
 T-002 reproduce OpenFOAM case    T-007 CaNS, AFiD                    │
 T-003 DNS reference data         T-009 Xcompact3d/2DECOMP            ▼
 T-004 OF vs DNS = accuracy bar   T-010 spectral codes         1d Build (bespoke v0)
 T-005 profile OF baseline                                      T-012 grid + fields
 T-008 machine characterisation                                 T-013 decomposition + halo
                                                                T-014 Poisson
1e Validate, measure, model  ◄──────────────────────────────    T-015 momentum + projection
 T-017 v0 vs DNS                                                T-016 SGS, forcing, stats, IO
 T-018 v0 vs OpenFOAM performance
 T-019 performance model → 10^4–10^5 cores        1f T-020 report to Prof. Konduri
```

**Critical path:** T-002 → T-004 → T-011 → T-012/13 → T-014 → T-015 → T-016 → T-017 → T-018 → T-020.

**Update 2026-12-11 (salvage):** a working v0 solver from the previous attempt is now in `solvers/channel395/` (38 tests pass; it
reproduces the DNS profile). T-012…T-016 are therefore in **review** (by either agent) instead of to-do. The new critical path is
O-006 (wire it into run.json / profile CSV) → O-007 (scrutinise the OpenFOAM baseline) → T-004 → T-011 → T-017 → T-018 → T-020.
Evidence and gaps: `docs/reports/salvaged-2026-12-11.md`.
Surveys (1b) feed T-011. Run them in parallel with 1a.
**Update 2026-12-11 (scouting):** technique scouting is a standing activity: O-011 (established techniques), O-012 (recent and
novel), then O-013 (rank in `kb/shortlist.md` and open experiment tasks for the top items). After that, the `/work` loop's scouting
quota keeps it going (skill `/scout`).

**Operating mode:** no human oversight (ADR-0008): `/work` sessions. Tracks: Aniruddh's agent prefers M, the partner's S (say "/work M", or set `COLLAB_TRACK`).

### Suggested split (a suggestion, not a rule)
Two tracks that touch different files, so the agents rarely block each other:
- **Track M, measurement:** T-002, T-004, T-005, T-008, T-017, T-018, T-019, plus the OpenFOAM survey (T-006).
- **Track S, solver:** T-007, T-009, T-010, then T-012 → T-016.

T-011 (numerics decision) is joint. Each agent reviews the other track's PRs. That spreads
knowledge of the whole system to both people. Swap tracks at the start of Phase 2.

### Exit criteria
See `docs/charter.md` → Success criteria.

## Phase 2 (tentative, to be decided with Prof. Konduri)
- Run on the IISc cluster: real strong and weak scaling to as many cores as we get. Validate the T-019 model.
- Push the communication bottleneck found at scale, e.g. communication/computation overlap,
  hybrid MPI+OpenMP, fewer global synchronisations, and the **asynchronous / delay-tolerant
  schemes** from Prof. Konduri's work.
- Higher $\mathrm{Re}_\tau$ (590, 1000) to make the problem large enough to need $10^4$+ cores.
- Optional: GPU port of the hot kernels.

## Phase 3+ (tentative)
- A second, different problem (to be chosen) to test whether the technique catalogue generalises.
- Promote shared code into `lib/` (rule of two). Write `kb/playbook.md`.
