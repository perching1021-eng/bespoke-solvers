// Included before reaction->correct(): the state the chemistry starts from (O-028).
autoPtr<OFstream> dump;
scalarField rho0;
if (dumpNext > 0)
{
    dump.reset(new OFstream(runTime.path()/("chem-" + Foam::name(dumpNext) + ".txt")));
    dump().precision(12);
    rho0 = thermo.rho()().primitiveField();
    dumpNext = -1;
}
const clockValue chemStart(true);
