# A-068 host6 scaling: addendum 4 (DRAFT, not sent; only if job 013's later calls are refused)

**Trigger:** one or more of job 013's harness calls ends with `rc=3` (the harness refused to start three times because the
1-minute load stayed at or above START_LOAD_MAX 2.5), so the call recorded no data. Written at 14:35 UTC on 15 Dec, while job 013
was in its first such wait (another user's batch, load about 13 with our job idle). The trigger depends only on whether a call
ran, never on a time.

**What changes:** nothing in the measurement. A continuation job runs the calls of job 013's loop that recorded no data, in the
same order, with the same build, keys, NODE, steps, mesh, placement (`h6pin` per call), sampler, pre-burn, prefix, h6check rules
(addendum 3), re-time limits (at most 2 per point, the last stands, then FAILED), control (`ofctl post`) and assembly
(`h6assemble.py` over job 013's main and re-time folders plus the continuation's).

**The one procedural difference:** before each call the continuation waits, without a time limit, until the 1-minute load
has stayed under 2.5 for 15 min in a row (checked every 20 s). Job 013 takes a single reading and waits up to 30 min, three
times. START_LOAD_MAX itself stays 2.5. Why: at 15:04–15:16 UTC a 12-min gap in the other user's sweep let job 013's ours
x4 re-time 1 start under load 2.2, and then the sweep returned and spoiled the whole round. This changes when a call starts,
not which data count.

**Folders:** the continuation writes to the same `perf-<machine>-m60x50x48-h6v9`, `-h6v9rt1`, `-h6v9rt2` folders job 013 would
have used for those calls (they don't exist yet, because a refused call writes nothing: `perf_channel395.sh` refuses before
its first `mkdir`), so the assembly and the scorecard manifest are unchanged. The continuation does not run job 013's opening
`rm -rf` of those folders, its build step or `ofctl pre`.

**Disclosure:** the gap between job 013's last data and the continuation's first, and the reason (the other user's batch), go
into the record notes. Points measured before the gap keep their verdicts.
