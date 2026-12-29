# A-077: transport stages in 32 bits; and the whole set of speed-ups together

GRI, `config/gri.ini`: two stages (O-029), kept matrices (A-075), cells below 800 K keep their rates longer (A-076), transport stages in 32 bits (A-077). host6, shared: **accuracy only**. Clean timing: record `speedups-timing`.
The stages hold the change since the start of the step, so rounding is relative to what one step changes. The sum is formed in 64 bits.

## 32-bit transport alone (on top of kept matrices, `accuracy-tables.txt` in record `a075-kept-factorisation`)
Against the same solver in 64 bits: largest gated change 1.2e-4 on 100x40 and 1.0e-4 on 200x80, which is the usual difference between any two builds with kept rates. Element totals the same to all digits printed.

## The whole set against the tight run

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| largest gated, 100x40 | 2.2e-4 (heat) | 2.4e-4 (OH) | 2.2e-4 (OH) | 1.2e-4 (heat) |
| largest gated, 200x80, 1 rank | 2.0e-4 (CO) | 2.5e-4 (OH) | 2.0e-4 (CO) | 1.7e-4 (heat) |
| largest gated, 200x80, 4 ranks | 1.9e-4 (CO) | 2.6e-4 (OH) | 2.0e-4 (CO) | 1.7e-4 (heat) |
| species over 1 % / 10 %, 100x40 | 11/2 | 7/1 | 9/1 | 9/1 |
| species over 1 % / 10 %, 200x80, 1 rank | 8/1 | 4/1 | 4/1 | 4/1 |
| species over 1 % / 10 %, 200x80, 4 ranks | 8/1 | 4/0 | 5/0 | 4/0 |
| *TDAC tutorial, 100x40, against OpenFOAM's own solution without TDAC* | *26/3* | *13/3* | *13/3* | *13/3* |

- **Limit for the set: 1e-3. Reached: 2.6e-4.**
- Fewer species are off than with TDAC, at every time.
- Element totals, largest error over all steps on 200x80: C 0.021, H 0.007, N 0.174, O 0.006 % (limit 0.2 %). On 100x40 N has 0.36 % in the first 0.2 ms, as before the speed-ups.
- Slow ignition (record `a076-cold-cells`), change of the ignition time: -1.7e-5, -1.6e-4, -5e-7, +3.6e-5 at 1400, 1300, 1250, 1200 K.
- `ctest` 3 of 3, built with `-Werror`.
- 400x160 with 4 ranks runs through to 0.5 s with the set (`earlier-set-400x160.txt`; that run had the rule on the rates, later replaced by the 800 K): stable on a third mesh, element totals at most 0.09 %.

## One reaction: 32-bit against 64-bit transport
Same settings, nothing kept, so the runs compare digit by digit (`one-reaction-32-against-64-bit.txt`). Largest rms change over range, over T, CH4, O2, CO2, H2O and heat:

| | 0.02 s | 0.05 s | 0.1 s | 0.2 s | 0.5 s |
|---|---|---|---|---|---|
| 100x40 | 1.8e-8 | 1.8e-8 | 1.2e-8 | 1.4e-9 | 2.3e-11 |
| 200x80 | 4.6e-8 | 5.3e-8 | 1.8e-8 | 2.5e-9 | 5.7e-13 |
| 400x160 | 1.3e-5 | 1.6e-6 | 4.3e-7 | 2.9e-8 | 5.9e-12 |

The difference dies out as the flame settles. On 400x160 it is larger early on, where the outlets react to small changes.
