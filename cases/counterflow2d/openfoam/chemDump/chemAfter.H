// Included after reaction->correct(): its time, and in the step after a DUMP_TIMES time also the states, in chemStates' format (O-028).
Info<< "chemistry: dt " << runTime.deltaTValue() << " time " << chemStart.elapsed() << endl;
if (dump)
{
    UPtrList<const volScalarField::Internal> RR(Y.size());               // not PtrList: the chemistry model owns these fields
    forAll(Y, i) RR.set(i, &mesh.lookupObject<volScalarField::Internal>("RR." + Y[i].name()));
    dump() << mesh.nCells() << ' ' << Y.size() << nl;
    forAll(rho0, c)
    {
        dump() << rho0[c] << ' ' << thermo.T()[c];
        forAll(Y, i) dump() << ' ' << Y[i][c];
        forAll(Y, i) dump() << ' ' << Y[i][c] + RR[i][c]*runTime.deltaTValue()/rho0[c];
        dump() << nl;
    }
    Info<< "chemistry: states written, dt " << runTime.deltaTValue() << endl;
}
for (const scalar t : dumpTimes) { if (mag(runTime.value() - t) < 1e-9) dumpNext = t; }
