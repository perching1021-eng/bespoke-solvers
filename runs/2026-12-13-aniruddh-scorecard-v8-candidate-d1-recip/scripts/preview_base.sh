#!/usr/bin/env bash
# B.1 preview of the v8 D1+recip confirmation base (results/v8d1/conf/D1-395b) against draft spec #152; not the card
cd /home/bespoke/bespoke-solvers || exit 1
B=results/v8d1/conf/D1-395b; E=results/v8d1/conf/eval-base; OF=results/o007/consistent-prof
mkdir -p $E
python3 cases/channel395/validate/compare.py --out $E/acc --sim $B/profile_face.csv --label ours --sim $OF/profile.csv --label OF \
  --halves ours $B/profile_face_h1.csv $B/profile_face_h2.csv --halves OF $OF/profile_h1.csv $OF/profile_h2.csv > $E/compare.txt 2>&1 || { tail $E/compare.txt; exit 1; }
DT=$(python3 -c "import json;print(json.load(open('$B/run.json'))['results']['dt'])")
cat > $E/manifest.json <<EOJ
{"_doc": "v8 D1+recip confirmation base: B.1 preview only", "accuracy": {"file": "acc/errors.json", "ours": "ours", "openfoam": "OF"},
 "configs": {"main": "$B/run.json"}, "dt": {"ours": $DT, "openfoam": 0.2}, "perf": {"ours": {}, "openfoam": {}}}
EOJ
python3 bench/score.py --spec results/wt-spec-d1/bench/eval/spec.json --manifest $E/manifest.json > $E/card.txt 2>&1; sed -n 1,12p $E/card.txt
echo "dt window mean $DT"
