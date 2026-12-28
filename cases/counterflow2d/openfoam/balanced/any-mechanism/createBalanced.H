const bool balanced(runTime.controlDict().subOrEmptyDict("balanced").getOrDefault<bool>("balanced", true)); // false: as stock
balancedODE cellODE(thermo);
const dimensionedScalar noRate(dimDensity/dimTime, Zero);
PtrList<volScalarField> RRb(Y.size()); forAll(Y, i) { RRb.set(i, new volScalarField(IOobject("RRb" + Y[i].name(), runTime.timeName(), mesh), mesh, noRate)); }
PtrList<scalarField> cYf(Y.size()); forAll(Y, i) { cYf.set(i, new scalarField(mesh.nCells(), Zero)); }
scalarField cTf(mesh.nCells(), Zero), rTf(mesh.nCells(), Zero), rho0f(mesh.nCells(), Zero);
auto balancedRate = [&](const label i) { return 1.0*RRb[i]; };
forAll(Y, i) { Y[i].oldTime(); }
thermo.T().oldTime();
