// Times OpenFOAM's chemistry on one snapshot and writes the states before and after, for chem_check (O-024).
// chemStates -case CASE -time T -dt DT [-out FILE]: solves the chemistry of every cell over DT from the snapshot, with the case's own
// chemistryProperties. The first solve finds each cell's sub-step (as in a running solver); the next five are timed, the best is kept.
#include "fvCFD.H"
#include "psiReactionThermo.H"
#include "BasicChemistryModel.H"
#include "reactingMixture.H"
#include "OFstream.H"
#include "clockValue.H"

int main(int argc, char *argv[])
{
    timeSelector::addOptions(false, false);
    argList::addOption("dt", "seconds");
    argList::addOption("out", "file");
    #include "setRootCase.H"
    #include "createTime.H"
    instantList times = timeSelector::select0(runTime, args);
    runTime.setTime(times.last(), times.size() - 1);
    #include "createMesh.H"

    const scalar dt = args.get<scalar>("dt");
    autoPtr<psiReactionThermo> pThermo(psiReactionThermo::New(mesh));
    psiReactionThermo& thermo = pThermo();
    thermo.validate(args.executable(), "h", "e");
    autoPtr<BasicChemistryModel<psiReactionThermo>> chem(BasicChemistryModel<psiReactionThermo>::New(thermo));
    PtrList<volScalarField>& Y = thermo.composition().Y();
    const volScalarField rho("rho", thermo.rho());

    chem->solve(dt);
    scalar best = GREAT;
    for (int r = 0; r < 5; ++r)
    {
        const clockValue t0(true);
        chem->solve(dt);
        best = min(best, scalar(t0.elapsed()));
    }
    const label n = mesh.nCells();
    Info<< "chemStates: " << n << " cells, dt " << dt << " s, " << 1e6*best/n << " us/cell (best of 5)" << nl;

    if (args.found("out"))
    {
        OFstream os(args.get<fileName>("out"));
        os.precision(16);
        os << n << ' ' << Y.size() << nl;
        for (label c = 0; c < n; ++c)
        {
            os << rho[c] << ' ' << thermo.T()[c];
            forAll(Y, i) os << ' ' << Y[i][c];
            forAll(Y, i) os << ' ' << Y[i][c] + chem->RR(i)[c]*dt/rho[c];
            os << nl;
        }
    }
    return 0;
}
