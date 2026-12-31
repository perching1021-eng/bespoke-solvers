# Which outlet would not switch: two quick tests for a later case

- **Code:** 08a2fbcc with the test switches of branch `apratim/O-034-flow-or-step`. One reaction, 200x80, a laptop, 8 ranks. Accuracy only. Nothing in the present case changes.
- **Measure:** rms of the difference over the range of the field.

## 1. Zero gradient for T and species, also where gas flows in
That it removes the switching is shown in record `2026-12-30-apratim-o034-flow-or-step` (section 4). New here: the settled flame does not depend on it. Tutorial's outlet against zero gradient (`raw/late.out`):

| time | T | CO2 | Ux |
|---|---|---|---|
| 0.1 s | 1.7e-2 | 2.0e-2 | 8.9e-3 |
| 0.2 s | 2.1e-3 | 2.4e-3 | 1.2e-3 |
| 0.3 s | 2.9e-4 | 3.2e-4 | 1.7e-4 |
| 0.5 s | 4.9e-6 | 5.4e-6 | 3.0e-6 |

So it is a different start, not a different flame. References of the present case cannot be used for it before about 0.3 s.

## 2. Returning gas at 2000 K (the start temperature) instead of 293 K
Not usable in our solver as it is: the step stays near 2.9e-6 s, so 20 ms take 6800 steps instead of 139. The largest velocity sits at the outlet's corner next to the air inlet and changes between 0.2 and 0.6 m/s from one saved time to another, although nothing flows in after about 3 ms. Cause not looked for. One run; the split-step series was stopped.
