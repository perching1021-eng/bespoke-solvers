if (balanced)   // mean rate of everything but the reaction over this step, for the next pass or step
{
    const scalar rdt = 1/runTime.deltaTValue(); const scalarField w(burn.primitiveField()/rho.primitiveField());
    forAll(Y, i) { cYf[i] = rdt*(Y[i].primitiveField() - Y[i].oldTime().primitiveField()) - nuM[i]*w; }
    cHf = rdt*(thermo.he().primitiveField() - thermo.he().oldTime().primitiveField()) - qF*w;
}
