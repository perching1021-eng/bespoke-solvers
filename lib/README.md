# lib/: shared code across bespoke solvers

Empty on purpose. **Rule of two:** code moves here from `solvers/<case>/src/` only once a second solver
needs it. Until then, specialising is the point. When something is promoted, it gets a README
(the module template), tests, and an entry in the technique card it implements.
