# O-014 timing series on aniruddh-lab-12900k-4, the same procedure as aniruddh-lab-12900k's final series (jobs 130 + 137 + 135):
# pimpleFoam stock/x4/x16; ours MESH=60x76x90 stock/x4/x16 (scorecard v2 replication); ours 40x50x60 stock/x4/x16 (the candidate
# scorecard mesh, if B.3b is redefined). run.dims mpi (the series policy), stock lengths of PR #49, whole machine idle (slot X), clocks.txt.
#QUEUE after=t008-m4
main() {
R=$HOME/bespoke-solvers; cd $R/results/wt-main3 || exit 1
. $R/results/deps/env-of.sh
M=aniruddh-lab-12900k-4; DIMS=mpi; P=results/bench/perf-$M
waitidle() { for i in $(seq 90); do awk '{exit !($1 < 1.0)}' /proc/loadavg && return 0; sleep 20; done; echo "load never fell below 1.0"; return 1; }
grep -q "steps_ours=410 steps_of=420" bench/perf_channel395.sh || { echo "lacks PR #49"; return 2; }
waitidle || return 3; o1=$(date -u +%FT%TZ); OF_ONLY=1 bench/perf_channel395.sh $M; rc1=$?; o2=$(date -u +%FT%TZ)
waitidle || return 3; u1=$(date -u +%FT%TZ); MESH=60x76x90 OURS_ONLY=1 DIMS=$DIMS bench/perf_channel395.sh $M; rc2=$?; u2=$(date -u +%FT%TZ)
waitidle || return 3; v1=$(date -u +%FT%TZ); OURS_ONLY=1 DIMS=$DIMS bench/perf_channel395.sh $M; rc3=$?; v2=$(date -u +%FT%TZ)
sleep 65
$R/results/queue/clocks.sh $o1 $o2 $P/of-*/record
$R/results/queue/clocks.sh $u1 $u2 $P-m60x76x90/ours-*/record
$R/results/queue/clocks.sh $v1 $v2 $P/ours-*/record
echo "rc OF $rc1, ours 60x76x90 $rc2, ours 40x50x60 $rc3 end $(date -u +%FT%TZ)"
return $(( rc1 || rc2 || rc3 ))
}
main "$@"; exit $?
