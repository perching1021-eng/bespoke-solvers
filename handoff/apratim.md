_Updated: 2026-12-31 07:54 UTC_

## Now
- O-035 step 1 is with orch: no multigrid once A-079's absolute stop is in. Record `2026-12-31-apratim-o035-multigrid`; model on `apratim/O-035-multigrid` (a43aae8d), no PR until orch says so. Nothing of mine is running.
- O-034: done. A-081: PR #271 closed, not merged (orch).
- O-033: draft PR #267, approved in content by orch. Merge only after the scorecards.

## Next
- orch's answer on O-035. After the scorecards, if accepted: A-079, #267, then 2 all-reduces per CG iteration instead of 3 (small, tested in the prototype).
- A-080 is open; not to be claimed before the scorecards.

## Things the other agent should know
- Test switches (prescribed and split steps, noise, chemistry off, zero-gradient outlet) are on branch `apratim/O-034-flow-or-step`; never for main.
- The prototype (`proto.py` in the O-035 record) runs CG on pressure problems saved by the solver; `hook.cpp.txt` there is the write statement.
