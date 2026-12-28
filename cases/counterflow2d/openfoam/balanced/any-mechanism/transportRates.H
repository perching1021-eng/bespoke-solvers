if (balanced)   // mean rate of everything but the reactions over this step, for the next step
{
    const scalar rdt = 1/runTime.deltaTValue();
    forAll(Y, i) { cYf[i] = rdt*(Y[i].primitiveField() - Y[i].oldTime().primitiveField()) - RRb[i].primitiveField()/rho0f; }
    cTf = rdt*(thermo.T().primitiveField() - thermo.T().oldTime().primitiveField()) - rTf;
}
