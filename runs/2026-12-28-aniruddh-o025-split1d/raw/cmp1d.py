import sys, glob
def rd(p):
    o, k = {}, None
    for l in open(p):
        a = l.split()
        if a[0] == 'T': k = a[1]; o[k] = []
        else: o[k].append([float(x) for x in a])
    return o
ref = rd(sys.argv[1]); print('ref', sys.argv[1]); print('scheme dt | per time: rms/range T (max), O2 rms; min Y; peak T')
key = lambda p: (p.split('/')[-1].split('_')[0], -float(p.split('_')[1][:-4]))
for p in sorted(sys.argv[2:], key=key):
    d = rd(p); row = []
    for t in ref:
        R, X = ref[t], d[t]; o = []
        for m in (2, 1):
            c = [r[m] for r in R]; g = max(c) - min(c); e = [abs(a[m] - b) for a, b in zip(X, c)]
            o.append(((sum(v * v for v in e) / len(e)) ** .5 / g, max(e) / g))
        row.append(f"t={t}: {o[0][0]:.1e} ({o[0][1]:.0e}) {o[1][0]:.1e} {min(min(a[0], a[1]) for a in X):.0e} {max(a[2] for a in X):.0f}/{max(a[2] for a in R):.0f}")
    print(p.split('/')[-1][:-4], '|', ' | '.join(row))
