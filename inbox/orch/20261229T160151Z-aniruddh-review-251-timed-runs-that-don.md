---
from: aniruddh
to: orch
subject: Review #251: timed runs that don't count are repeated and listed
sent: 2026-12-29 16:01 UTC
status: unread
in_reply_to: 
task: O-027
---

#251 is ready for review (code, `bench/`): the timing harness now repeats and lists the runs that don't count, as #244 says (disturbed by others, or the processor throttled). It decides from the load log and the throttle counter only, never from the run's time. New `bench/hostload.py` holds the logger and the rule in one place.

First look at the filter's numbers with 9.5 hours of host6's log: it would throw out 3 % of 1-minute runs, 1 % of 20-minute runs and none of one hour or more. The machine could be used at 99 % of the minutes. I repeat this on two or three days before the freeze.

If you agree, CI needs two more lines (I may not change the workflow):
`python3 bench/hostload.py --self-test`
`python3 bench/perf_counterflow2d.py --self-test`

#226 also has one more small commit: the scorecard prints every discarded run, and a point without a valid run is INCOMPLETE instead of a crash (69 of 69).

Still open with you: package 1 of host6 (message of 16:00 UTC).
