#!/usr/bin/env python3
"""A-011: apply ADR-0007 gate B.3b's formula to pimpleFoam itself. Part (a): eps_ref - eps_base <= k sqrt(s_ref^2 + s_base^2) per quantity;
part (b): the refined run passes the OpenFOAM bar itself (eps_ref + k s_ref <= bar = eps_OF_stock + slack). k, slack from bench/eval/spec.json."""
import json, sys
spec = json.load(open('bench/eval/spec.json'))['accuracy']; k, slack = spec['uncertainty_k'], spec['slack']
ld = lambda f: json.load(open(f))['runs']['sim']
stock = ld('.collab/coord/runs/2026-12-11-aniruddh-o007-of-consistent/errors.json')
def sig(s, q): return s['sigma'][q] if 'sigma' in s else None
pairs = [(a, b) for a, b in zip(sys.argv[1::2], sys.argv[2::2])]
for bf, rf in pairs:
    b, r = ld(bf), ld(rf)
    print(f"base {bf}\nref  {rf}")
    print(f"  {'q':7}{'eps_base':>9}{'eps_ref':>9}{'diff':>8}{'tol(a)':>8} (a)   {'eps+ks':>8}{'bar':>8} (b)")
    for q in spec['quantities']:
        sb, sr = sig(b, q), sig(r, q)
        if sb is None:  # o007-of-consistent stores sigma per quantity in halves
            sb = b.get('halves', {}).get(q, {}).get('sigma')
        d = r[q] - b[q]; tol = k * (sb ** 2 + sr ** 2) ** 0.5
        bar = stock[q] + slack
        print(f"  {q:7}{b[q]:9.4f}{r[q]:9.4f}{d:+8.4f}{tol:8.4f} {'PASS' if d <= tol else 'FAIL'}  {r[q] + k * sr:8.4f}{bar:8.4f} {'PASS' if r[q] + k * sr <= bar else 'FAIL'}")
    print(f"  Re_tau base {b['Re_tau']:.1f} ref {r['Re_tau']:.1f}; rel err {100*b['Re_tau_rel_err']:.1f} % -> {100*r['Re_tau_rel_err']:.1f} %\n")
