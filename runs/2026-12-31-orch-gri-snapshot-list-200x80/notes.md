# GRI on 200x80: does the list of snapshot times change the result?

The scored runs cut their steps to land on the snapshot times 0.02, 0.05, 0.1, 0.2, 0.3 and 0.5 s. The timed runs have no output. Question by orch and `apratim` (O-034): is the accuracy shown for the scored run also that of the timed one?

- **Code:** `solvers/counterflow2d` of the frozen solver (tree b718ace7, commit 08a2fbcc), `config/one-reaction.ini` + `config/gri.ini`, 200x80, 0.1 m/s, 2 ranks. Mechanism files from the tutorial of OpenFOAM v1912.
- **Machine:** a small cloud container. Accuracy only, the wall times in `raw/runs.txt` are not benchmarks.
- **Runs:** one with the scored list; four without any earlier snapshot, ending at 0.1, 0.2, 0.3 and 0.5 s. 3367 steps with the list, 3364 without, to 0.5 s.
- **Measure:** as in `cases/counterflow2d/accuracy.py`: rms over the range on 100x40, relative for heat and peak T, mm for the flame.

**Result: at most 6.8e-5 (OH), T at most 4.0e-6, at every gated time** (`raw/compare.txt`). That is below 1 % of every bar. So the timed run is as accurate as the scored one on this mesh.
It says nothing about 400x160, where one reaction moves by 1.2e-3 at 0.1 s with the list (record `a081-first-step`).
