# Playbook: from a problem to a bespoke solver (grows over the phases)

This is the long-term deliverable. Start with the questions we already know to ask, and refine them after each phase.

## 1. Problem anatomy (answer before choosing any method)
- Equations and their type (elliptic parts? stiffness?), and which terms dominate cost.
- Geometry and grid: box or complex? Which directions are homogeneous or periodic? Is stretching needed?
- Boundary conditions, and any symmetries usable for transforms.
- The quantity of interest and the accuracy needed (what counts as "solved").
- The time-scale separation that limits $\Delta t$ (convective, viscous, acoustic).
- The problem size now and at the target core count. Cells per core at the target $p$.

## 2. Map anatomy → techniques
For each structural property, the matching cards in `techniques/` (e.g. "two periodic directions" → [fft-tridiagonal-poisson](techniques/fft-tridiagonal-poisson.md)).

## 3. Baseline and bar
Run the general-purpose code, profile it, and set the accuracy bar.

## 4. Build in verified layers
_Filled in after Phase 1, from what actually worked._
