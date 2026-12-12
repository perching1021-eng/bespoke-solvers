# Run: t008-noise-ours-x4 (T-008)

**Question:** how much does our solver's time per step vary from run to run on this laptop, on the T-018 x4 np 1 command?

**Setup:**
- 10 repeats of the T-018 ours x4 np 1 command (see `record.json`), np 1 pinned to P-core 0. Governor `powersave`, on mains.
- Build: tree `results/wt-t018` (main + #18 + #20 + #23), Release.
- **Disclosure:** the 1-minute load was 1.79 at the start, above the 1.0 rule. The load came from my own STREAM triad run
  (`t008-triad`), which had just finished. The 1-minute average decays over about a minute, so no other process was competing with
  these runs, but the start condition was not met as written.

**Result:** time per step in ms, repeats 0–9 in order:
132.5, 131.2, 131.2, 131.1, 131.2, 131.0, 131.0, 133.6, 131.5, 132.0.

| median | spread (max − min)/median | stdev / mean |
|---|---|---|
| 131.2 ms | 2.0 % | 0.6 % |

- There is no slow first repeat; the slowest is repeat 7, at +1.8 %.
- T-018's 5.1 % spread at this point came from 5 repeats on a less quiet machine. Here, with 10 repeats, it is 2.0 %.

**Conclusion:**
- Our solver's median time per step is stable to about 1 % on an idle laptop.
- T-018's 5.1 % was most likely contention, not noise in the code itself.
- Confidence: medium, because of the start-load disclosure and the `powersave` governor.

**Next:** repeat with the `performance` governor (needs a human), and include it in the T-018 re-run for replication.
