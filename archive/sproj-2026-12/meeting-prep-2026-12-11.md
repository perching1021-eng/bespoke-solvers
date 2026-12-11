---
tags: [meeting, prof, prep]
---
# Meeting prep: Prof. Konduri, Thu 2026-12-11, 15:00

> [!tip] Short on time?
> Read §0 (what to say first), §1 (the paper), §4–5 (your questions and what to add) and §7 (what to leave with). Fill in §8 during the meeting. Sources: the supporting PDF (`papers/2014-async-fd-supporting-notes.pdf`), [[journal]], your Teams message of 2026-12-10. Written by Claude, 2026-12-10.

---
## 0. Your 30-second status (say it early)
- "I read the 2014 paper and reproduced its main results from scratch: the order drops to one with asynchrony, the error grows linearly with the mean delay, and the AT scheme recovers second order. I found one subtlety I'd like to ask you about." (§2)
- "I built a small benchmark kit: a strong-scaling runner, and a tool that counts MPI calls per time step (global reductions and halo messages). It's tested on my laptop. OpenFOAM isn't installed yet: I was waiting for your answer on the version."
- "My laptop has 4 fast and 4 slow cores, and its memory bandwidth saturates at about 2 cores. So it can *count* communication, not show 100k-core behaviour. The plan: count per step, build a model, validate on a cluster."

---
## 1. The 2014 paper in 10 minutes
Donzis & Aditya, *Asynchronous finite-difference schemes for partial differential equations*, J. Comput. Phys. 274 (2014). **Prof. Konduri is the second author** (K. Aditya), so expect him to probe this.

**The problem.** A PDE solver split over $P$ PEs (processing elements: one core / MPI rank each) must exchange halo values every step. The normal (synchronous) algorithm waits for them. At large $P$ that waiting dominates: communication can take longer than computing, and one slow PE (load imbalance, OS noise) idles its neighbours, and through them everyone. Non-blocking MPI does not remove this, because the **numerical scheme itself** needs the neighbour's value at the current step.

**The idea.** Don't wait: at a PE-boundary point, use the latest value that has arrived, possibly $\tilde k$ steps old. For the 1D heat equation with forward Euler and central differences (right edge of a PE):
$$u_i^{n+1}=u_i^n+r_\alpha\big(u_{i+1}^{\,n-\tilde k}-2u_i^n+u_{i-1}^n\big),\qquad r_\alpha=\frac{\alpha\,\Delta t}{\Delta x^2}.$$
The delay is random: $\Pr(\tilde k=k)=p_k$, with mean $\bar k=\sum_k k\,p_k$.

**Three results, with the intuition you should be able to say in words:**

| result | statement | why |
|---|---|---|
| **Stability survives** | if the synchronous scheme has $\sum_j\lvert c_j\rvert\le1$, the asynchronous one is stable for *any* delays and any $P$ | a delay moves a coefficient to an older time level without changing its size, so the sum of absolute coefficients is unchanged |
| **Accuracy does not** | average error $\approx\frac{N_B}{N}\,\bar k\,r_\alpha\,\langle\lvert\dot u\rvert\rangle_B\sim\bar k\,P\,\Delta x$: **first order**, whatever the scheme's original order | each boundary point gets an extra local error $-\alpha k\,\dot u\,\Delta t/\Delta x^2$. With $\Delta t\sim\Delta x^2$ that is $O(1)$: it never shrinks. It sits only on the $N_B\approx2P$ boundary points, so averaging over all $N$ points multiplies it by $N_B/N\sim P\,\Delta x$ |
| **Order can be recovered** | asynchrony-tolerant (AT) stencils, e.g. Eq. (76): $\dfrac{u^{\tilde n}_{i+2}-u^{\tilde n}_{i+1}-u^n_i+u^n_{i-1}}{2\Delta x^2}$, give second order again | the delayed values enter as a *difference* (weights $b_1+b_2=0$), so their common staleness, about $k\,\Delta t\,\dot u$, cancels whatever $k$ is |

**Consequences to have ready:**
- **Strong scaling** (fixed $N$, more $P$): the error grows linearly with $P$.
- **Weak scaling** ($N/P$ fixed): the error stops decreasing under refinement, so the scheme is **inconsistent**.
- The error depends on the **machine** ($P$, and the network through $\bar k$), not only on $\Delta x$ and $\Delta t$.
- Other fix: $\Delta t\sim\Delta x^3$ restores second order, but the number of steps grows like $N^3$.
- **Trap:** removing the global time-step reduction by fixing $\Delta t$ while refining makes the average error *grow*, like $1/\Delta x$ (paper's Table 2).
- **Hidden assumption behind AT:** the two delayed values $u_{i+1}$ and $u_{i+2}$ share **one** delay, because they travel in one message. The paper writes the same $\tilde n$ for both and its Table 3 uses a single $k$, without stating why. If the delays differ, an $O(1)$ term $-\tfrac12(k_2-k_1)\,r_\alpha\,\dot u$ comes back.
- Also tested on Burgers' equation and decaying Burgers turbulence: asynchronous statistics match synchronous ones once the grid is converged.
- **Take-home:** every synchronisation point is a scaling wall, and relaxing one has a numerical price you can design around.

Deeper: supporting PDF §1–4 and its one-page summary.

---
## 2. Your reproduction, and the finding to raise (Q8)
**Reproduced** (`bench/async-paper/`): at fixed $P=8$, synchronous slope $-2.00$, asynchronous $-1.05$ to $-1.13$. At fixed $N/P$ the error plateaus near $10^{-2}$. The error is linear in $\bar k$. The AT scheme with delays on the right side only gives slope $-2.0$ even when every message is late.

**The finding.** With delays on *both* sides of each PE, the natural move is to use Eq. (76) at the right edge and its mirror image at the left edge. In your runs this drops to **first order even with no delays at all**.
- *Why:* take a jump across the interface (left PE $+1$, right PE $-1$). Both AT rows return exactly zero, $\tfrac12(-1+1-1+1)=0$, so neither equation "sees" a mismatch between the two PEs. Their opposite-sign $O(\Delta x)$ truncation errors then build an $O(\Delta x)$ jump that pollutes the whole solution.
- One-sided use is fine: the neighbour across the interface keeps the standard stencil, which does see the jump.

**How to raise it:** as a question, not a correction. "When I applied the AT stencil on both sides of an interface, I lost second order even without delays. I think it's because the two AT rows can't see a jump between the PEs. Is that known, and do the 2017 high-order schemes handle it?" Have supporting PDF §5 open: the figure is there.

*Optional, only if the mood is relaxed:* Eq. (68) prints the exact solution's phase as $\kappa x+\phi_\kappa-ct$; for $u_t+cu_x=\alpha u_{xx}$ it should be $\kappa(x-ct)+\phi_\kappa$ (found while reproducing: with the printed form, every mode except $\kappa=1$ shows an $O(1)$ "error").

---
## 3. From the paper to the OpenFOAM task
**What differs.** The paper: explicit, structured, 1D finite differences. channelFoam: **implicit** finite volume, stored as an unstructured mesh, so every step solves linear systems (momentum, then pressure, usually twice).

**Where channelFoam waits for other cores, every step:**
- **Halo exchange** (neighbours only): in every matrix–vector product, and in every gradient or interpolation at processor boundaries.
- **Global reductions** (`MPI_Allreduce`: everyone waits for everyone): 2–3 per linear-solver iteration (dot products, residual norm) × tens to hundreds of pressure iterations, plus the Courant number, continuity errors and the mean-velocity forcing.

**Why it stops scaling** ([[notes/05-scaling-wall-10k-cores|notes/05]]): computing per core shrinks like $1/P$; a reduction costs about $\alpha\log_2P$ plus the wait for the slowest core; and the number of reductions per step *grows* with $P$ (more iterations, because the preconditioner only works within each core's subdomain). Where the curves cross is the wall.

So the paper's **lesson** carries over fully. Its **method** (AT stencils) carries over only partly: stale values inside an implicit linear solve change the *solver*, not one stencil (that is the area of asynchronous and pipelined Krylov solvers).

**From 10k to 100k cores.** Cells per core: $10^9/10^5=10^4$, but $10^8/10^5=10^3$. At 100k cores, costs that are invisible at 10k can take over: data that grows with $P$ on every core, one file directory per core (I/O), the multigrid coarsest level gathered onto a few cores. This is what "bad data structures" might mean (candidates (a)–(e) in §5).

**Exploiting the structure (your question 3).** The channel mesh is a structured box, but OpenFOAM stores it like any unstructured mesh: cells and faces with index lists ("face addressing"). So every matrix–vector product reads index arrays and jumps around memory.
- **What $i,j,k$ structure buys:** no index arrays (less memory traffic, vectorisable stencils), simpler halo exchange, matrix-free operators. For the pressure equation, the channel is periodic in $x$ and $z$, so FFTs in $x$ and $z$ plus small tridiagonal solves in $y$ could replace the iterative solver, as dedicated channel-flow codes do.
- **What it costs:** it stops being OpenFOAM's general machinery and gets close to writing a specialised solver. FFT solvers need all-to-all transposes, which have their own limits at 100k cores. Other geometries are lost.
- **So his answer decides the project:** "make OpenFOAM's machinery scale for this case" versus "make this channel case scale by any means". If his answer is vague, ask that directly.

---
## 4. Your five questions: what each answer would mean

| your question | possible answers | what changes |
|---|---|---|
| 1. Strong scaling, with $E(p)=\dfrac{p_0\,T(p_0)}{p\,T(p)}$ as the metric? Target at 100k? | yes, with a target; or weak scaling; or time-to-solution | you need $p_0$ and the mesh size: a 1-billion-cell case can't run on 1 core, so $p_0$ is perhaps $10^3$–$10^4$. Ask for both |
| 2. AT schemes in OpenFOAM, or fix the bad data structures? | data structures only; both; AT later | data structures → measure, profile, rework internals. AT → research-level finite-volume derivation (the paper lists FV as future work) |
| 3. Exploit $i,j,k$ structure? | yes; no; partly (structured kernels behind OpenFOAM's interfaces) | yes = a specialised path with big possible gains; no = stay inside the `lduMatrix` world (§3) |
| 4. Version and case | ESI v2606, Foundation 14, foam-extend; `channel395` scaled up or a lab case | unblocks the install (a 1–2 h build that runs in the background) |
| 5. Build on exaFOAM? | build on it; check it first; ignore | if "check first": read their published results before measuring anything |

---
## 5. Ask these too (not in your message)
1. **Machine access:** will we get an allocation, on which machine, and when? Without runs at scale, everything is a model.
2. **Problem size** at 100k cores (cells per core), and the Reynolds number.
3. **Constraints:** may we change OpenFOAM's source freely, or should it be a separate library? Must results match standard OpenFOAM exactly?
4. **Deliverable and timeline:** what should exist by when? Is "laptop counts + calibrated model + one prototype that cuts reductions" a good first milestone?
5. **Which data structures**, if his answer stays general. Candidates: (a) data that grows with the number of cores on every core; (b) one file directory per core; (c) linear solver: reductions per iteration, multigrid coarsest level; (d) the face-based matrix format; (e) the processor-boundary exchange.
6. **The 10k-core figure:** from which machine and case? Any data?
7. **Q8**, the AT finding (§2), if time allows.
8. **Split of work** between you and your teammate, and whether he expects one joint deliverable or one each.
9. *(optional)* How is "one delay for the whole halo" guaranteed in a real implementation, e.g. with one-sided communication, where a buffer could be overwritten while it is being read? (See the hidden assumption in §1.)

---
## 6. Questions he might ask you
Try answering out loud before opening each one.

> [!question]- Summarise the paper in two sentences.
> Letting PEs compute with stale halo values keeps the scheme stable but makes the error first order, growing with $P$ and the mean delay, and inconsistent under weak scaling. Asynchrony-tolerant stencils, designed so the delayed terms cancel, recover the order.

> [!question]- Why is the asynchronous scheme still stable?
> A delay only moves a coefficient to an older time level; its size is unchanged, so the bound $\sum_j\lvert c_j\rvert\le1$ still holds. It is a *sufficient* condition, in the $\infty$-norm.

> [!question]- Why does the error grow with $P$, and why is weak scaling worse?
> The extra error is created only at PE-boundary points, about $2P$ of them. Averaged over $N$ points it scales like $P/N\sim P\,\Delta x$. With $N/P$ fixed, that fraction never shrinks, so the error never converges.

> [!question]- What makes a stencil asynchrony-tolerant?
> Its weights on the delayed points sum to zero, so the staleness term (about $k\,\Delta t\,\dot u$, the same for both points in one message) cancels for any delay $k$.

> [!question]- Why not just fix $\Delta t$ to get rid of the global time-step reduction?
> If $\Delta t$ is fixed while you refine, $\Delta t/\Delta x^2$ grows, and so does the asynchronous error term: the average error grows like $1/\Delta x$ (Table 2).

> [!question]- Where does channelFoam wait for other cores in one time step?
> Halo exchanges in every matrix–vector product and boundary gradient; global reductions in every linear-solver iteration (dot products, residual norms), plus the Courant number and the mean-velocity forcing (§3).

> [!question]- Why do *you* think OpenFOAM stops scaling around 10k cores?
> Offer hypotheses, not claims: the number of global reductions per step, multiplied by latency plus waiting, grows while the work per core shrinks; iteration counts rise with $P$; at higher counts, data that grows with $P$ and file I/O. "I want to measure the counts per step before deciding."

> [!question]- What can a laptop tell you about 100k cores?
> The *counts* per step (reductions, halo messages, bytes) don't depend on the machine, and the per-core computing cost can be measured. A latency model then predicts the wall for a given network. It can't give timings at scale: shared-memory MPI is faster than a network, and memory bandwidth saturates early.

> [!question]- What would you do in the first two weeks?
> Install the agreed version; run the baseline case; count reductions and halo messages per step (`mpicount`) and profile; rank the synchronisation points by cost; calibrate the model; read exaFOAM's results. Then propose the first change.

---
## 7. Leave the meeting with
- [ ] OpenFOAM distribution and version
- [ ] baseline case, mesh size, target core count
- [ ] direction: internals only, or AT too? Is exploiting the $i,j,k$ structure allowed?
- [ ] success metric: $E(p)$ relative to which $p_0$, and what target value
- [ ] machine access and timeline
- [ ] first deliverable, and the date of the next check-in
- [ ] split of work with your teammate

---
## 8. Notes during the meeting

| topic | his answer | follow-up |
|---|---|---|
| version / distribution | | |
| baseline case, mesh, core count | | |
| strong vs weak, metric, target | | |
| AT schemes? | | |
| exploit structure? | | |
| which data structures | | |
| machine access, timeline | | |
| constraints (source, identical results) | | |
| exaFOAM | | |
| Q8 (AT finding) | | |
| first deliverable, next meeting | | |
| split of work (you / teammate) | | |

After the meeting: paste these notes into Claude Code. It will move the answers to "Settled" in [[00-assumptions-and-open-questions]], update the plan in `CLAUDE.md`, and log it in [[journal]].
