{
    const scalar dt = runTime.deltaTValue();
    const scalarField& hOld = thermo.he().oldTime().primitiveField();
    scalarField xi(1); label nHard = 0;
    forAll(burn, c)
    {
        scalar s = 0, sc = 0;
        forAll(Y, i) { if (i != inertIndex) { cellODE.Y0[i] = Y[i].oldTime()[c]; cellODE.cY[i] = balanced ? cYf[i][c] : 0; s += cellODE.Y0[i]; sc += cellODE.cY[i]; } }
        cellODE.Y0[inertIndex] = 1 - s; cellODE.cY[inertIndex] = -sc;
        cellODE.h0 = hOld[c]; cellODE.cH = balanced ? cHf[c] : 0; cellODE.p = p[c]; cellODE.T = thermo.T()[c];
        // Two rate evaluations are enough where the burnt fraction is tiny or the rate hardly changes over the step (Heun against Euler).
        const scalar r0 = cellODE.rate(0, 0), r1 = cellODE.rate(dt, r0*dt), e1 = 0.5*dt*mag(r1 - r0);
        if (e1 < quickAbs || e1 < quickRel*0.5*dt*(r0 + r1)) { burn[c] = 0.5*rho[c]*(r0 + r1); continue; }
        ++nHard;
        cellODE.T = thermo.T()[c]; xi[0] = 0; scalar dx = dt;
        cellSolver->solve(0, dt, xi, dx);
        burn[c] = rho[c]*xi[0]/dt;
    }
    if (runTime.timeIndex() % 100 == 0) Info<< "cells integrated with the ODE solver: " << returnReduce(nHard, sumOp<label>()) << endl;
    Qdot.primitiveFieldRef() = qF*burn.primitiveField();
}
