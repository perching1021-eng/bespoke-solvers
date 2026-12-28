{
    rho0f = rho.oldTime().primitiveField();
    cellODE.integrate(runTime.deltaTValue(), Y, thermo.T().oldTime().primitiveField(), p.primitiveField(), rho0f, cYf, cTf, RRb, rTf);
    scalarField q(mesh.nCells(), Zero); forAll(Y, i) { q -= composition.Hc(i)*RRb[i].primitiveField(); }
    Qdot.primitiveFieldRef() = q;
}
