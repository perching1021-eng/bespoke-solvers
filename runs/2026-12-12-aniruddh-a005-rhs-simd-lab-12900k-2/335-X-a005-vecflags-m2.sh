#!/usr/bin/env bash
# A-005: which GCC pass keeps the third omp simd loop of Channel::rhs scalar ("latch block not empty")? Compile-only: channel.cpp of build-a005
# (85c83c8) with extra flags, one at a time; report "vectorized N loops" for rhs and the 'bad loop form' count. No runs.
R=$HOME/bespoke-solvers; cd $R || exit 1
. results/deps/env-of.sh
O=$R/results/a005ab/vecflags; mkdir -p $O
gcc --version | head -1
for fl in none -fno-tree-pre -fno-predictive-commoning -fno-tree-loop-distribution -fno-tree-loop-distribute-patterns -fno-unswitch-loops -fno-split-loops -fno-tree-loop-im -fno-ipa-cp-clone -fno-gcse -fno-tree-ch -fno-tree-sink -fno-code-hoisting -fno-tree-dominator-opts -fno-tree-vrp -fno-tree-forwprop -fno-thread-jumps; do
python3 - $R/results/build-a005/compile_commands.json $O "$fl" <<'PY'
import json, shlex, subprocess, sys, re
cc = [c for c in json.load(open(sys.argv[1])) if c["file"].endswith("case/channel.cpp")][0]
args = shlex.split(cc["command"]) if "command" in cc else cc["arguments"]
i = args.index("-o"); args[i + 1] = "/dev/null"
fl = sys.argv[3]; extra = [] if fl == "none" else [fl]
rep = f"{sys.argv[2]}/vec{fl}.txt"
r = subprocess.run(args + extra + [f"-fopt-info-vec-all={rep}"], cwd=cc["directory"], capture_output=True, text=True)
t = open(rep).read()
m = re.findall(r"channel\.cpp:109:\d+: note: vectorized (\d+) loops in function", t)
bad = len(re.findall(r"channel\.cpp:1[2-9]\d:\d+: missed:\s+bad loop form", t))
print(f"{fl:40s} rc {r.returncode} rhs vectorized loops {m} bad-loop-form {bad}")
PY
done
echo "end $(date -u +%FT%TZ)"
