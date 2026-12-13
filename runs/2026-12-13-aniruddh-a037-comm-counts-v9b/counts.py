#!/usr/bin/env python3
"""A-037 scouting: ours' communication COUNTS per rank per step at p = 3e5 and 1e6 (v9's strong and weak points), before and after
each synchronous candidate technique. Counts, not times: no alpha/beta enters (orch 12:28/12:32 UTC: rank by messages,
synchronisations and bytes removed; the network is ASSUMED until O-002).

Structure (from the code, solvers/channel395/src/core/poisson_mg.{hpp,cpp}, case/channel.cpp, case/main.cpp):
  - 3 multigrid solves per step (one per RK3 stage), 2 fixed V(2,1) cycles each -> C = 6 cycles per step;
  - per cycle and level: 2 (pre + post) = 6 red/black sweeps, each after a ghost exchange, + residual (1) + interpolation (1)
    = 8 exchanges (main.cpp MgHaloPlan: 2 (pre + post) + 2); A-023 skips the first one on a level whose phi starts at 0, so the
    code does 7 there (the measured messages are 1.1-1.5x below the model's, results/scout-comm/audit.json);
  - an exchange is x (2 messages) and then z (2 messages, x ghosts included: corners right) = 4 messages, 2 neighbour rounds;
  - global all-reduces per step: 1 CFL (max, time.cfl_every 1) + 3 bulk velocity (flow-rate forcing, one per stage) + 3 multigrid
    mean shifts (one per solve with a fixed cycle count) = 7;
  - agglomeration (group collectives): per cycle a gather (down) and a scatter (up) per agglomeration step + one all-gather of the
    coarsest level; the steps as v9's model counts them, ceil(log_4(p / 25));
  - momentum halos: 40 messages per step (mpicount, job 354), 20 rounds.
Levels L and bytes per step are v9's model values at each point (results/scout-comm/breakdown.json, which reproduces v9).
Run from the repo root: python3 results/scout-comm/counts.py"""
import json, math

B = json.load(open("results/scout-comm/breakdown.json"))
C, E0, MOM_MSG, MOM_RND, GLOBAL0 = 6, 8, 40, 20, 7
# v9b (orch 13:12 UTC): network messages are counted against MPI's DEFAULT placement, not against "every message crosses the
# network" (v9). NODE ranks per node is an ASSUMPTION until O-002, like alpha/beta. decomp.cpp: MPI_Cart_create(reorder 0), so
# ranks are row-major, z fastest; with p_z >= NODE (true at 3e5-1e6) a node holds a 1 x NODE strip in z: its x faces (2 NODE)
# and the strip's two z ends cross the network, 98 of 192 messages per exchange. Bytes: the same fraction (equal faces assumed).
NODE = 48
NET_DEFAULT = (2 * NODE + 2) / (4 * NODE)
COARSE_RND = math.ceil(math.log2(25))   # the coarsest all-gather over <= 25 ranks: tree rounds
# critical-path rounds per step (counts, no alpha/beta): neighbour rounds + group collectives x log2(group) (a gather or scatter
# tree; the coarsest all-gather log2(25)) + global all-reduces x ceil(log2 p) (recursive doubling)
PTS = [(k, r) for k in ("strong", "weak") for r in B[k] if r["p"] in (300000, 1000000)]


def base(r):
    L = r["levels"]; nag = math.ceil(math.log(r["p"] / 25) / math.log(4))
    return {"L": L, "nag": nag, "ex": E0, "msg_per_ex": 4, "rnd_per_ex": 2, "cycles": C, "global": GLOBAL0, "p": r["p"],
            "group": C * (2 * nag + 1), "group_rounds": C * (2 * nag * 2 + COARSE_RND), "bytes_mg": r["bytes_mg"],
            "bytes_mom": r["bytes_mom"], "net_frac": NET_DEFAULT}


def totals(s):
    mg_ex = s["cycles"] * s["ex"] * s["L"]
    msgs = mg_ex * s["msg_per_ex"] + MOM_MSG
    rounds = mg_ex * s["rnd_per_ex"] + MOM_RND
    path = rounds + s["group_rounds"] + s["global"] * math.ceil(math.log2(s["p"]))
    return {"msgs": msgs, "net_msgs": msgs * s["net_frac"], "rounds": rounds, "group": s["group"], "global": s["global"],
            "syncs": rounds + s["group"] + s["global"], "path": path,
            "net_MB": (s["bytes_mg"] + s["bytes_mom"]) * s["net_frac"] / 1e6}


def tech(name, s):
    s = dict(s)
    if name == "baseline":
        pass
    elif name == "ca-depth2":          # one exchange per red-black pair (2-deep ghosts), interpolation into the ghosts, post pair free
        s["ex"] = 4                     # pre pair 1 (0 if phi = 0), pre pair 2, residual (2-deep), interpolation; post pair 0
        s["bytes_mg"] *= 6.5 / 7.5      # planes per level-visit: 2 + 2 + 2 + 0.5 (coarse) vs 4 + 1 + 0.5 + 2 (A-023 skip: 4.5 vs 6.5)
    elif name == "warm-1cycle":        # phi warm-started from the previous step's same stage, 1 V(2,1) cycle per solve
        s["cycles"] = 3; s["group"] = 3 * (2 * s["nag"] + 1); s["group_rounds"] /= 2; s["bytes_mg"] *= 0.5
    elif name == "node-aware":         # x-z rank blocks of 6 x 8 per node (NODE = 48 ranks): only node-boundary faces cross the network
        s["net_frac"] = (2 * 6 + 2 * 8) / (4 * NODE)
    elif name == "agg-16":             # agglomerate 4 x 4 (16) ranks per step instead of 2 x 2
        nag = math.ceil(math.log(s["p"] / 25) / math.log(16)); s["group"] = C * (2 * nag + 1)
        s["group_rounds"] = C * (2 * nag * 4 + COARSE_RND)   # a 16-rank gather is a 4-round tree: the depth does not shrink
    elif name == "fused-reductions":   # mean shift fused into the stage's bulk sum; CFL max fused into stage 3's (custom op)
        s["global"] = 3
    elif name == "axis-concurrent":    # x and z posted together where no corner is read (sweeps, residual); interpolation keeps 2
        s["rnd_per_ex"] = (7 * 1 + 1 * 2) / 8
    elif name == "fp16-halo":          # 16-bit payloads in the FP32 correction cycles (every cycle after a cold first one)
        s["bytes_mg"] *= 0.55          # mixed mode (A-016): every level's halos are FP32 already; 16 bit halves them; the finest
                                        # level's FP64 residual exchange (~1/10 of the planes) stays
    elif name == "overlap":            # hides exposure, removes nothing
        pass
    elif name == "pressure-last":      # existing option (O-016): 1 solve per step; rejected at the v7 CFL (time-splitting error)
        s["cycles"] = 2; s["group"] = 2 * (2 * s["nag"] + 1); s["group_rounds"] /= 3; s["global"] = 1 + 1 + 1; s["bytes_mg"] /= 3
    return s


STACKS = {"stack-exact": ["ca-depth2", "node-aware", "fused-reductions", "agg-16"],      # the R = 1 items (no numerics change)
          "stack-all": ["ca-depth2", "node-aware", "fused-reductions", "agg-16", "warm-1cycle"]}


def tech_stack(name, s):
    if name not in STACKS:
        return tech(name, s)
    for nm in STACKS[name]:
        s2 = tech(nm, s)
        if nm == "warm-1cycle":
            s2["group"] = s["group"] / 2       # halves whatever agglomeration schedule is in place
            s2["group_rounds"] = s["group_rounds"] / 2
        s = s2
    return s


NAMES = ["baseline", "ca-depth2", "warm-1cycle", "node-aware", "agg-16", "fused-reductions", "axis-concurrent", "fp16-halo",
         "overlap", "pressure-last", "stack-exact", "stack-all"]
out = {}
for kind, r in PTS:
    b = base(r)
    t0 = totals(tech("baseline", b))
    print(f"\n{kind} p={r['p']:.0e}: {r['n']:.0f} cells/rank, L={b['L']} levels, {b['nag']} agglomeration steps")
    print(f"  {'technique':18s} {'msgs':>6s} {'net msgs':>8s} {'rounds':>6s} {'group':>5s} {'global':>6s} {'path':>6s} {'net MB':>7s}"
          f"   removed: msgs  net-msgs  path  net-bytes")
    for nm in NAMES:
        t = totals(tech_stack(nm, b))
        rm = lambda k: 1 - t[k] / t0[k]
        print(f"  {nm:18s} {t['msgs']:6.0f} {t['net_msgs']:8.0f} {t['rounds']:6.0f} {t['group']:5.0f} {t['global']:6.0f} "
              f"{t['path']:6.0f} {t['net_MB']:7.2f}   {rm('msgs'):+6.0%} {rm('net_msgs'):+8.0%} {rm('path'):+6.0%} {rm('net_MB'):+8.0%}")
        out.setdefault(f"{kind}|{r['p']}", {})[nm] = dict(t, removed={k: rm(k) for k in ("msgs", "net_msgs", "syncs", "path", "net_MB")})
print(f"\nnetwork baseline: MPI default placement, {NET_DEFAULT:.3f} of messages off-node ({NODE} ranks per node ASSUMED); "
      f"node-aware 6 x 8: {(2 * 6 + 2 * 8) / (4 * NODE):.3f} (vs every message on the network: -{1 - 28 / 192:.0%})")
out["_assumptions"] = {"ranks_per_node": NODE, "net_frac_default": NET_DEFAULT, "net_frac_node_aware": (2 * 6 + 2 * 8) / (4 * NODE),
                       "bytes": "same off-node fraction as messages (equal faces)"}
json.dump(out, open("results/scout-comm/counts.json", "w"), indent=1)
