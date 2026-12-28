// Balanced flow-chemistry coupling for any mechanism (O-022 reference build). Not in OpenFOAM.
// OpenFOAM's own chemistry model and ODE solver (chemistryProperties: solver ode), with a constant source added to the rates: the mean transport
// rate of the last step. Per cell, from the old-time state, over the step:  dc/dt = omega + sC,  dT/dt = (chemical part) + sT.
#include "psiReactionThermo.H"
#include "thermoPhysicsTypes.H"
#include "StandardChemistryModel.H"
#include "ode.H"
typedef ode<StandardChemistryModel<psiReactionThermo, gasHThermoPhysics>> stockODE;
class balancedODE : public stockODE
{
    mutable scalarField sC_; mutable scalar sT_ = 0;
public:
    balancedODE(psiReactionThermo& thermo) : stockODE(thermo), sC_(this->nSpecie(), Zero) {}
    using stockODE::solve;
    virtual void derivatives(const scalar t, const scalarField& c, scalarField& dcdt) const
    {
        stockODE::derivatives(t, c, dcdt);
        forAll(sC_, i) { dcdt[i] += sC_[i]; }
        dcdt[sC_.size()] += sT_;
    }
    // Y0, T0, p, rho0: old-time state. cY [1/s], cT [K/s]: transport rates. On exit RR: mean chemical rates [kg/m3/s], rT: of temperature.
    void integrate(const scalar dt, const PtrList<volScalarField>& Y, const scalarField& T0, const scalarField& p, const scalarField& rho0,
                   const PtrList<scalarField>& cY, const scalarField& cT, PtrList<volScalarField>& RR, scalarField& rT)
    {
        const label n = this->nSpecie(); scalarField c(n), c0(n);
        forAll(T0, k)
        {
            scalar T = T0[k], pk = p[k], left = dt;
            forAll(c, i)
            {
                const scalar f = rho0[k]/this->specieThermo_[i].W();
                c[i] = c0[i] = f*Y[i].oldTime()[k]; sC_[i] = f*cY[i][k];
            }
            sT_ = cT[k];
            while (left > SMALL) { scalar d = left; this->solve(c, T, pk, d, this->deltaTChem_[k]); left -= d; }
            this->deltaTChem_[k] = min(this->deltaTChem_[k], this->deltaTChemMax_);
            forAll(c, i) { RR[i][k] = ((c[i] - c0[i])/dt - sC_[i])*this->specieThermo_[i].W(); }
            rT[k] = (T - T0[k])/dt - sT_;
        }
    }
};
