const dictionary balDict = runTime.controlDict().subOrEmptyDict("balanced");
const bool balanced(balDict.getOrDefault<bool>("balanced", true)); // false: same integrator, no transport rate in it (as stock)
const label iF = composition.species().find("CH4"), iO = composition.species().find("O2");
scalarList nuM(Y.size(), Zero);
nuM[iF] = -1; nuM[iO] = -2*composition.W(iO)/composition.W(iF);
nuM[composition.species().find("CO2")] = composition.W(composition.species().find("CO2"))/composition.W(iF);
nuM[composition.species().find("H2O")] = 2*composition.W(composition.species().find("H2O"))/composition.W(iF);
scalar qF = 0; forAll(Y, i) { qF -= composition.Hc(i)*nuM[i]; }
burntFuelODE cellODE(composition, iF, iO, nuM, 5.2e16, 14906, qF);
dictionary odeDict; odeDict.add("solver", word("Rosenbrock34")); odeDict.add("absTol", balDict.getOrDefault<scalar>("absTol", 1e-11)); odeDict.add("relTol", balDict.getOrDefault<scalar>("relTol", 1e-6));
const scalar quickAbs = balDict.getOrDefault<scalar>("quickAbs", 1e-10), quickRel = balDict.getOrDefault<scalar>("quickRel", 3e-3); // 0, 0: ODE solver in every cell
autoPtr<ODESolver> cellSolver(ODESolver::New(cellODE, odeDict));
volScalarField burn(IOobject("burn", runTime.timeName(), mesh), mesh, dimensionedScalar(dimDensity/dimTime, Zero)); // fuel burnt [kg/m3/s]
PtrList<scalarField> cYf(Y.size()); forAll(Y, i) { cYf.set(i, new scalarField(mesh.nCells(), Zero)); }
scalarField cHf(mesh.nCells(), Zero);
forAll(Y, i) { Y[i].oldTime(); }
thermo.he().oldTime(); thermo.T().oldTime();
auto balancedRate = [&](const label i) { return nuM[i]*burn; };
