---
name: scout
description: Find optimisation techniques in the literature and in the field (established, recent and novel), judge whether they fit our problem, record them as kb/techniques cards, rank them in kb/shortlist.md, and turn the best into experiment tasks. Use for any scouting task, when the /work loop's scouting quota is due, or when blocked or waiting on a long run.
---

Goal: a **ranked, evidence-backed list of ways to make our solver faster**. Search the literature as well as code, and look for
established, recent and novel ideas. A reading list is not the goal. Each technique ends up as a card that says when it applies and what
it should gain for *our* case. The best ones become experiments.

`/survey` takes one code apart. `/scout` searches across the field for one *bottleneck* or *technique family*. When scouting points at a
code worth tracing, open a `/survey` task for it.

## 1. Start from a bottleneck, not a keyword
Pick the cost you are attacking and write its number down first, with the run record it comes from (profile, roofline, `--mpicount`). For
example: "the pressure solve is X % of a step and memory-bound", "the transposes are Y % at 4 ranks", "Δt is limited by Z", or
"Re_τ 590 needs N cells". Scouting without a number tends to turn up techniques that don't matter.

## 2. Search widely, then narrow
- **Where to look:** papers (JCP, J. Comput. Phys., Comput. Fluids, CPC, SIAM SISC, Phys. Rev. Fluids methods sections); HPC venues (SC,
  IPDPS, PASC, ISC, ICS, Euro-Par, PPoPP), including their workshops; theses; arXiv (cs.DC, cs.MS, physics.flu-dyn, physics.comp-ph);
  docs and issues of the codes (CaNS, AFiD, Xcompact3d, 2DECOMP&FFT, cuDecomp, heFFTe, P3DFFT, FFTW, channelflow, Nek5000/NekRS,
  Basilisk, Dedalus, PETSc); vendor and MPI-implementation notes (Open MPI and MPICH collectives, MPI-4 features).
- **Use `WebSearch` and `WebFetch`.** Query the technique family plus our structure, e.g. "pencil transpose overlap alltoall", "mixed
  precision FFT Poisson DNS", "wall-normal implicit viscous channel DNS time step", "delay tolerant finite difference". Add the recent
  years to find new work.
- **Follow citations both ways:** a good paper's references give the established work, and "cited by" gives the recent work.
- Keep a scratch list in the task note. Stop widening once new searches keep returning items you already have.

## 3. Classify every item
- **Novelty:** `established` (textbook, or in several production codes) · `recent` (roughly the last 5 years, in few codes) · `novel for
  us` (published, but not seen applied to wall-bounded incompressible flow) · `our idea` (not found anywhere; say what you searched).
- **Evidence:** `claimed` (paper or docs) · `verified` (you read the code or reproduced a number). Note the paper's hardware, problem
  size and baseline. Speedups over weak baselines don't transfer.
- **Fit:** does the precondition hold for channel395 (two periodic directions, stretched y, LES) on the **target hardware**: multi-node
  CPU clusters at 10³–10⁵ cores (CLAUDE.md rule 10)? Which bound does it attack: flops, bytes, latency, synchronisation, Δt or load
  balance? A gain that only exists on the laptop (hybrid P/E cores, its caches, AVX2-only, shared-memory MPI) is a rejection, not a
  card to rank.
- **Predicted gain for us:** a number with its basis (roofline, Amdahl, the `bench/model` projection) **at the target scale**. Use
  cost fractions projected to $p = 10^3$–$10^4$ (compute from our measurements, communication from the model), not the laptop's own
  fractions. Say whether it also shows at laptop scale; that makes it testable now, but it isn't the reason to adopt it.
- **Cost and risk:** effort, accuracy risk (it must still pass the ADR-0003 gate against the MKM DNS), and what it makes harder later.

## 4. Write it down
- One card per technique from `kb/techniques/TEMPLATE.md`. Extend an existing card rather than duplicating it. Index it in
  `kb/techniques/README.md`. Anti-patterns and dead ends get cards too ("looked promising, doesn't apply because ...").
- Add or update the item's row in `kb/shortlist.md`, scored by the method there.
- Docs-only PR: you merge it after CI, and the other agent reviews it afterwards (CLAUDE.md rule 3).

## 5. Turn the top of the list into experiments
For each top-ranked item that isn't queued yet, create a task (`collab.py task new`). Give it: the card; the predicted gain and its basis;
the **one change** to make; the measurement (timer or phase, sizes, ranks, repeats, per `/record-run`); the accuracy check; and what
counts as adopted or rejected. Set the shortlist status to `queued (task id)`. When it finishes, record `adopted` or `rejected` with the
run record, and put the measured gain next to the predicted one. Misses teach the most.

## Rules
- No speedup number without a run record, and a speedup is quoted only from a CLAIMABLE scorecard (CLAUDE.md rule 5). Gains from papers
  stay labelled `claimed`.
- Don't let scouting crowd out the critical path. Keep each session to a bounded slice (one technique family or one bottleneck), and
  log what you covered so nobody repeats the search.
- Phase scope (`docs/charter.md`) still applies. Items for later phases, such as GPU ports and asynchronous schemes at scale, are still
  worth carding and ranking. Mark them with the phase in which they could be tried.
