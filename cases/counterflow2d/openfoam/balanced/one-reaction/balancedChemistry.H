// Balanced flow-chemistry coupling for ONE irreversible global reaction (O-022 reference build). Not in OpenFOAM.
// Per cell, over the time step and at constant pressure:  dY/dt = cY + nu*r(Y,T),  dhs/dt = cH + q*r,  from the OLD-time state,
// where cY, cH are the mean transport rates of the last pass. Only the reaction part goes back to the equations, as an explicit source.
// One unknown: xi, the mass of fuel burnt per mass of gas. OpenFOAM's own ODE solver, species thermo and rate constants.
class burntFuelODE : public ODESystem
{
    const basicSpecieMixture& comp_;
    const label F_, O_;
    const scalarList& nuM_;   // change of mass fraction per unit xi
    const scalar A_, Ta_, q_;
public:
    scalarList Y0, cY; scalar h0, cH, p; mutable scalar T;
    burntFuelODE(const basicSpecieMixture& c, label F, label O, const scalarList& nuM, scalar A, scalar Ta, scalar q)
    : comp_(c), F_(F), O_(O), nuM_(nuM), A_(A), Ta_(Ta), q_(q), Y0(nuM.size()), cY(nuM.size()), h0(0), cH(0), p(1e5), T(300) {}
    label nEqns() const { return 1; }
    scalar rate(const scalar t, const scalar xi) const
    {
        scalar YF = 0, YO = 0, n = 0; const scalar h = h0 + cH*t + q_*xi;
        FixedList<scalar, 16> Y;
        forAll(Y0, i) { Y[i] = Y0[i] + cY[i]*t + nuM_[i]*xi; n += Y[i]/comp_.W(i); }
        YF = max(Y[F_], scalar(0)); YO = max(Y[O_], scalar(0));
        for (label it = 0; it < 50; ++it)
        {
            scalar H = -h, C = 0;
            forAll(Y0, i) { H += Y[i]*comp_.Hs(i, p, T); C += Y[i]*comp_.Cp(i, p, T); }
            const scalar d = H/C; T = min(max(T - d, scalar(200)), scalar(4000));
            if (mag(d) < 1e-9*T) break;
        }
        const scalar rho = p/(constant::thermodynamic::RR*T*n);
        return A_*Foam::exp(-Ta_/T)*(rho*YF/comp_.W(F_))*sqr(rho*YO/comp_.W(O_))*comp_.W(F_)/rho;
    }
    void derivatives(const scalar t, const scalarField& y, scalarField& dydx) const { dydx[0] = rate(t, y[0]); }
    void jacobian(const scalar t, const scalarField& y, scalarField& dfdx, scalarSquareMatrix& dfdy) const
    {
        const scalar e = 1e-8, dt = 1e-10;
        dfdy(0, 0) = (rate(t, y[0] + e) - rate(t, y[0] - e))/(2*e);
        dfdx[0] = (rate(t + dt, y[0]) - rate(t, y[0]))/dt;
    }
};
