#!/usr/bin/env bash
# A-005: which of the three omp simd i-loops in Channel::rhs (and the WALE loop in updateNut) did not vectorise, and why.
# Compile-only (channel.cpp of build-a005 and build-a005c, -fopt-info-vec-all); no runs.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
O=$R/results/a005ab
for v in B C; do bd=$R/results/build-a005; [ $v = C ] && bd=$R/results/build-a005c; python3 - $bd/compile_commands.json $O $v <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
o, v = sys.argv[2], sys.argv[3]
r = subprocess.run(args + [f"-fopt-info-vec-all={o}/vecall-{v}.txt"], cwd=cc["directory"], capture_output=True, text=True)
print("vec-all", v, "rc", r.returncode, r.stderr[-300:])
PY
echo "-- $v: rhs (lines 109-206) and updateNut (246-294) loop verdicts"
grep -E "channel.cpp:(1[0-9][0-9]|20[0-6]|2[4-8][0-9]|29[0-4]):[0-9]+: (optimized|missed): (loop|couldn|not vectorized)" $O/vecall-$v.txt | sed 's#^.*channel.cpp:#channel.cpp:#' | sort -t: -k2,2n -u | cut -c1-220 | head -40
done
echo "end $(date -u +%FT%TZ)"
