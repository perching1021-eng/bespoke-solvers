# Module: balance

**Owner of last major change:** aniruddh · **Task(s):** O-027 · **ADR:** 0011

## Purpose
Evens out the chemistry between ranks. The flame crosses only some blocks, and a cell in it costs many times more than a cell outside.

## Interface
```cpp
balance::Share share(comm);
int keep = share.plan(cost);          // cost of each of my rows; I do rows [0, keep) myself and share.guests() rows of others. Collective
share.out(mine, guests, width);       // rows I give away -> their new ranks. Collective
share.back(guests, mine, width);      // results -> the places the rows came from. Collective
```
The caller owns all arrays. `guests` needs room for `share.guests()` rows. A plan stays valid until the next `plan`.

## Algorithm
Each rank publishes its total predicted cost (one allgather). All ranks then pair givers and takers in rank order from the same numbers, so they agree without more messages. A giver sends
its last rows until the agreed amount is reached. Ranks within 3 % of the mean load neither give nor take. The caller predicts a row's cost by the integration steps the cell took last time.

## Performance notes
On the GRI case (100x40, 4 ranks as 4 x 1, record `o027-gri-100x40`) the slowest rank's kernel time over the mean falls from 2.53 to 1.04. Not timed on an idle machine yet. Per step: one allgather of one number per rank, then point-to-point messages between paired ranks only. The allgather and the loop over all ranks grow with
the number of ranks, and pairs are not chosen by distance; both need another look at $10^3$ ranks and more.

## Tests
`sharing()` in `tests/test_flow.cpp`: uneven costs end up within 5 % of the mean, and every row comes back to its place with its result. The solver tests also compare four ranks, with balancing, against one.
