#!/usr/bin/env bash
# A-005: which rhs loop GCC does not vectorise ("latch block not empty"): compile channel.cpp of build-a005 with -fdump-tree-vect-details
# and list, per analysed loop, its source line and the verdict. Compile-only; no runs.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
O=$R/results/a005ab; D=$O/vectdump; mkdir -p $D
python3 - $R/results/build-a005/compile_commands.json $D <<'PY'
import json, shlex, subprocess, sys
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = sys.argv[2] + "/channel.o"
r = subprocess.run(args + [f"-fdump-tree-vect-details={sys.argv[2]}/vect.txt"], cwd=cc["directory"], capture_output=True, text=True)
print("dump rc", r.returncode, r.stderr[-300:])
PY
ls -la $D | head
F=$D/vect.txt; echo "-- functions: $(grep -c '^;; Function' $F)"
awk '/^;; Function/{fn=$0} /Analyzing loop at .*channel.cpp:1[0-9][0-9]|Analyzing loop at .*channel.cpp:20[0-6]/{print fn " | " $0} /LOOP VECTORIZED|latch block not empty|not vectorized: /{ if (fn ~ /rhs/) print "    " $0 }' $F | sed 's#/home/[^ ]*/channel395/##' | cut -c1-200 | uniq | head -60
echo "end $(date -u +%FT%TZ)"
