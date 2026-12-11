---
tags: [papers]
---
# Papers

## Donzis & Aditya (2014), *Asynchronous finite-difference schemes for PDEs*, J. Comput. Phys. 274, 370–392
- **The paper:** `2014-jcp-async 2.pdf` in this folder (from the prof).
- **Supporting notes (19 pp):** `2014-async-fd-supporting-notes.pdf`
  - §0 background beyond UMC-202 (method of lines, truncation error, stability three ways, Lax equivalence, minimal MPI);
  - §1–4 the paper condensed: idea, stability, accuracy loss, order recovery;
  - §5 *(extra)* my independent reproduction, with one finding not in the paper;
  - §6 *(extra)* what it means for channelFoam;
  - one-page summary, understanding-check questions, model answers.
- **LaTeX source:** `2014-async-fd-notes-latex-src.zip`. **Reproduction code:** `../bench/async-paper/`.

**One-paragraph takeaway.** Letting ranks compute with stale halo values keeps the scheme **stable**, but the error at PE boundaries gains a term $\propto\tilde k\,\Delta t/\Delta x^2$. On average that makes the scheme first order, with error $\propto\bar{\tilde k}\,P\,\Delta x$, and inconsistent under weak scaling. Stencils designed to cancel that term (*asynchrony-tolerant* schemes) recover the order. The project-level lesson: **every synchronisation point is a scaling wall, and the numerical error can depend on the machine.**

## Next to read
- Aditya & Donzis (2017), *High-order asynchrony-tolerant finite difference schemes for PDEs*, J. Comput. Phys. 350, 550–572 (arXiv:1702.00496): the general method.
- Aditya et al. (2019), *A scalable weakly-synchronous algorithm for solving PDEs* (arXiv:1911.05769): the MPI implementation side (one-sided communication).
