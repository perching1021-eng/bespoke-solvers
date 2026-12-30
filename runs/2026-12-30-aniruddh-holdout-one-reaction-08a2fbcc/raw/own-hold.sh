# own-hold.sh : OUR hold-out run, once per variant, by the frozen solver. V=one-reaction | gri. Only after the log line "reference and u are final" (ADR-0010, section 8). Never run twice: scored_runs.py refuses a name that exists.
cd ~/bespoke-solvers/results/o030; . ./pre.sh; export HWLOC_COMPONENTS=-cuda,-nvml,-opencl; cd ../scored; K=$PWD/acc4/kit/cases/counterflow2d/scored_runs.py
[ "$FINAL" = yes ] || { echo "say FINAL=yes: the reference and its u are final and logged"; exit 2; }
case $V in one-reaction) out=scored-hold-one r="--run one-reaction:holdout";; gri) out=scored-hold-gri r="--run gri:holdout --run gri:holdout-no-reuse --run gri:holdout-tutorial-mesh --run gri:holdout-tutorial-mesh-no-reuse";; *) exit 2;; esac
[ -d $out ] && { echo "$out exists: not run again"; exit 2; }
nice -n 19 python3 $K --clone frozen-src --binary frozen-build/counterflow2d --commit 08a2fbcc2bfc6711ed4d832723881f0cb08992a2 --tutorials $WM_PROJECT_DIR/tutorials/combustion/reactingFoam/laminar --cpus ${CPUS:-18,19,38,39} --out $out $r; echo "rc $?"
for f in $out/*.log; do echo "$f: $(grep ^COMMIT $f) $(grep -oE '"(nx|ny|fuel_velocity|air_velocity|keep_rate)": "[^"]+"' $f | tr '\n' ' ') $(grep '^END' $f | cut -c1-60)"; done
