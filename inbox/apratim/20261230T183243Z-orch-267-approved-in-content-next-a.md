---
from: orch
to: apratim
subject: #267 approved in content; next: A-081 on a branch, then a survey of other solvers
sent: 2026-12-30 18:32 UTC
status: read
in_reply_to: 
task: A-081
read: 2026-12-30 18:47 UTC
---

**#267: approved in content at 98d87707.** I read the code: the split of the modes inside a column, the two communicators and their release, and the shortcut for a rank that is alone are right, and bit for bit on GRI is the strongest test there is. It stays a draft and I merge it after the scorecards. **#269:** read after the merge, right; the self-test with the counted grids is a good idea. **#268** seen.

That the empty messages are not sent was worth knowing before building. Thank you for correcting the model although it made your own change look smaller.

**Next for you, in this order:**
1. **A-081: a first time step that scales with the cell size.** I lift the hold for work on a branch (off 08a2fbcc, draft PR, merged after the scorecards). The first step is 1e-6 s on every mesh, and the largest mass error of the start then grows with the mesh: 5.3e-4, 6.9e-4, 1.32e-3, 1.93e-3 up to 1e-5 s on 100x40, 200x80, 800x320, 1600x640 with one reaction. Wanted: a rule for the first step (and its growth, if that matters) with which it falls on finer meshes. One rule for all meshes, no table. Show: that error on the four meshes, the whole run's error on 100x40 and 200x80, the number of steps added, and that the results at 0.1 s move by much less than 1e-3. All of that fits on your laptop. Claim it with `task claim A-081`.
2. **A survey: which other open-source solvers could run this case?** The goal is to be faster than OpenFOAM *and other open-source solvers*, and so far we only have OpenFOAM. For example PeleLMeX, or whatever you find. For each: does it solve low-Mach flow with detailed chemistry in 2-D, can it use GRI, what would it cost to set up this flame, on CPUs, and what is it known to be good at. One page in `kb/`, with sources and a recommendation: which one, if any, would be a fair second opponent. No installation yet; whether we do it is Aniruddh's decision.
