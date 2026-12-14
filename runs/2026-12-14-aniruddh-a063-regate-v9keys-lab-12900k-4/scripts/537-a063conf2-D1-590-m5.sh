#!/usr/bin/env bash
# A-063 (batch C) re-gate, D1-590 hold-out, on lab-5 (Aniruddh 13:45 UTC 14 Dec: lab-3/4/5 for the accuracy gates, <= 4 cores, monitor on).
# Same procedure as jobs 534/535 on lab-4; build = #196 head 6d0fe968 = 4bdffc2a + #201 (case.re_tau_target accepted; numerics identical). Run with nohup outside lab-5's queue, whose STOP (12 Dec
# board-sensor trip) stays in place. Because that STOP already exists, monitor.sh would not log a new trip, so this wrapper is the armed
# guard: it reads monitor.sh's thermal.log (wmi5 = field 8) and, on > 105 C at two readings in a row, stops the run (mpirun is the
# wrapper subshell's child, stopped by parent PID) and reports FAILED (machine).
C=6d0fe968
Q=$HOME/bespoke-solvers/results/queue
echo "== 537 D1-590 m5 start $(date -u +%FT%TZ) load $(cut -d' ' -f1 /proc/loadavg) wmi5 $(tail -n 1 $Q/thermal.log | awk '{print $8}')"
( . $HOME/bespoke-solvers/results/a063/a063conf2.inc; conf_run D1-590 ) &
J=$!; hot=0; last=""; maxw=0
while kill -0 $J 2>/dev/null; do
  l=$(tail -n 1 $Q/thermal.log)
  if [ "$l" != "$last" ]; then
    last=$l; w5=$(echo "$l" | awk '{print $8+0}'); [ "$w5" -gt "$maxw" ] && maxw=$w5
    if [ "$w5" -gt 105 ]; then hot=$((hot + 1)); else hot=0; fi
    if [ $hot -ge 2 ]; then
      echo "== THERMAL-TRIP $(date -u +%FT%TZ) wmi5=${w5}C > 105 C twice: stopping the run -> FAILED (machine)"
      pkill -TERM -P $J; kill -TERM $J; break
    fi
  fi
  sleep 20
done
wait $J; rc=$?
echo "== 537 end $(date -u +%FT%TZ) rc=$rc max wmi5 ${maxw}C"
