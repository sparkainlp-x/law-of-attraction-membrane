# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""v0.2.0: regime search for original 8/8, hybrid claims,
delay x gain map. Claims frozen in prereg_v0.2.0.md."""
import json
import numpy as np
from attraction import summarize

SEEDS = list(range(101, 165))
ROBUST = list(range(201, 265))
R = {}


def score_c1_c4(needy, focused, grateful):
    return {
        "C1": bool(grateful["lock_rate"] >= focused["lock_rate"]
                   and focused["lock_rate"] - needy["lock_rate"] >= 0.05),
        "C2": bool(focused["ttl_median_censored"]
                   < needy["ttl_median_censored"]),
        "C3": bool(focused["energy_median"] < needy["energy_median"]),
        "C4": bool(grateful["final_err_median"]
                   < focused["final_err_median"]
                   < needy["final_err_median"]),
    }


# ---- Part A: regime search ----
sigmas = [0, 0.01, 0.02, 0.03, 0.05, 0.07, 0.10]
variants = {
    "control_a1.5_d0": dict(alpha=1.5, delay=0),
    "supercritical_a2.5_d0": dict(alpha=2.5, delay=0),
    "delayed_a1.5_d1": dict(alpha=1.5, delay=1),
}
cells = []
for sigma in sigmas:
    foc = summarize("focused", SEEDS, sigma=sigma)
    gra = summarize("grateful", SEEDS, sigma=sigma)
    for vname, kw in variants.items():
        nee = summarize("needy", SEEDS, sigma=sigma, **kw)
        sc = score_c1_c4(nee, foc, gra)
        cells.append({"sigma": sigma, "variant": vname,
                      "needy": nee, "focused": foc, "grateful": gra,
                      "scores": sc, "c1_c4_all": all(sc.values())})
        print(f"A sigma={sigma} {vname}: {sc} "
              f"nee_lock={nee['lock_rate']:.3f} "
              f"err g/f/n={gra['final_err_median']:.3f}/"
              f"{foc['final_err_median']:.3f}/"
              f"{nee['final_err_median']:.3f}", flush=True)
R["regime_cells"] = cells
passing = [c for c in cells if c["c1_c4_all"]]
R["A1"] = bool(passing)
R["A3"] = not any(c["c1_c4_all"] for c in cells
                  if c["variant"] == "control_a1.5_d0")
# sigma boundary for C4 (any variant)
c4_by_sigma = {s: any(c["scores"]["C4"] for c in cells
                      if c["sigma"] == s) for s in sigmas}
R["c4_by_sigma"] = {str(k): v for k, v in c4_by_sigma.items()}
R["A4"] = bool(any(c4_by_sigma.values())
               and not c4_by_sigma[sigmas[-1]])

# verify C5-C8 at quietest passing cell (prefer sigma>0 if exists)
def verify_c5_c8(sigma, seeds):
    alphas = [0.2, 0.5, 1.0, 1.5, 1.9, 2.1, 2.5, 3.0]
    locks = {a: summarize("needy", seeds, sigma=sigma,
                          alpha=a)["lock_rate"] for a in alphas}
    c5 = all(locks[a] >= 0.80 for a in alphas if a <= 1.5) and \
        all(locks[a] < 0.20 for a in alphas if a > 2.0)
    d0 = summarize("needy", seeds, sigma=sigma, alpha=1.5, delay=0)
    d1 = summarize("needy", seeds, sigma=sigma, alpha=1.5, delay=1)
    c6 = d0["lock_rate"] - d1["lock_rate"] >= 0.30
    foc_s = summarize("focused", seeds, sigma=sigma, shock_step=1000)
    gra_s = summarize("grateful", seeds, sigma=sigma, shock_step=1000)
    c7 = foc_s["relock_rate"] >= 0.80 and gra_s["relock_rate"] <= 0.20
    gra_n = summarize("grateful", seeds, sigma=1.0)
    foc_n = summarize("focused", seeds, sigma=1.0)
    c8 = gra_n["final_err_median"] > foc_n["final_err_median"]
    return {"sigma": sigma, "C5": bool(c5), "C6": bool(c6),
            "C7": bool(c7), "C8": bool(c8),
            "c5_locks": {str(k): v for k, v in locks.items()},
            "c6_locks": [d0["lock_rate"], d1["lock_rate"]],
            "c7_relock": [foc_s["relock_rate"], gra_s["relock_rate"]],
            "c8_err": [gra_n["final_err_median"],
                       foc_n["final_err_median"]]}


if passing:
    nonzero = [c for c in passing if c["sigma"] > 0]
    chosen = max(nonzero or passing, key=lambda c: c["sigma"])
    # loudest (largest-sigma) passing cell = boundary cell
    R["chosen_cell"] = {"sigma": chosen["sigma"],
                        "variant": chosen["variant"]}
    R["c5_c8_at_chosen"] = verify_c5_c8(chosen["sigma"], SEEDS)
    R["A2"] = all(R["c5_c8_at_chosen"][k]
                  for k in ("C5", "C6", "C7", "C8"))
    # robustness: same cell, fresh seeds
    kw = variants[chosen["variant"]]
    nee = summarize("needy", ROBUST, sigma=chosen["sigma"], **kw)
    foc = summarize("focused", ROBUST, sigma=chosen["sigma"])
    gra = summarize("grateful", ROBUST, sigma=chosen["sigma"])
    R["robust_c1_c4"] = score_c1_c4(nee, foc, gra)
    R["robust_c5_c8"] = verify_c5_c8(chosen["sigma"], ROBUST)
    print("chosen", R["chosen_cell"], R["c5_c8_at_chosen"],
          "robust", R["robust_c1_c4"], flush=True)
else:
    R["A2"] = False

# ---- Part B: hybrid ----
HYB = dict(alpha=0.5, kf=1.0, deadband=0.05)
hyb = summarize("hybrid", SEEDS, sigma=0.10, **HYB)
foc = summarize("focused", SEEDS, sigma=0.10)
gra = summarize("grateful", SEEDS, sigma=0.10)
nee = summarize("needy", SEEDS, sigma=0.10, alpha=1.5)
hyb_s = summarize("hybrid", SEEDS, sigma=0.10, shock_step=1000, **HYB)
foc_s = summarize("focused", SEEDS, sigma=0.10, shock_step=1000)
hyb_n = summarize("hybrid", SEEDS, sigma=1.0, **HYB)
foc_n = summarize("focused", SEEDS, sigma=1.0)
gra_n = summarize("grateful", SEEDS, sigma=1.0)
hyb_d2 = summarize("hybrid", SEEDS, sigma=0.10, delay=2, **HYB)
nee_d2 = summarize("needy", SEEDS, sigma=0.10, alpha=1.5, delay=2)
hyb_nodb = summarize("hybrid", SEEDS, sigma=0.10,
                     alpha=0.5, kf=1.0, deadband=0.0)
R["hybrid"] = {"primary": hyb, "focused": foc, "grateful": gra,
               "needy": nee, "shock": hyb_s, "focused_shock": foc_s,
               "noise": hyb_n, "focused_noise": foc_n,
               "grateful_noise": gra_n, "delay2": hyb_d2,
               "needy_delay2": nee_d2, "no_deadband": hyb_nodb}
R["H1"] = bool(hyb["lock_rate"] >= 0.95
               and hyb["final_err_median"] < foc["final_err_median"]
               and hyb["final_err_median"] < gra["final_err_median"])
R["H2"] = bool(hyb_s["relock_rate"] >= 0.80
               and hyb_s["relock_ttl_median"] is not None
               and foc_s["relock_ttl_median"] is not None
               and hyb_s["relock_ttl_median"]
               <= foc_s["relock_ttl_median"])
R["H3"] = bool(hyb_n["final_err_median"] < gra_n["final_err_median"]
               and hyb_n["lock_rate"] >= foc_n["lock_rate"])
R["H4"] = bool(hyb_d2["lock_rate"] >= 0.80
               and nee_d2["lock_rate"] <= 0.20)
R["H5"] = bool(hyb["energy_median"] < 0.7 * nee["energy_median"])
R["H6"] = bool(hyb_nodb["energy_median"] >= hyb["energy_median"]
               and abs(hyb_nodb["lock_rate"] - hyb["lock_rate"]) <= 0.05)
print("hybrid", hyb, "\nH:", [R[f"H{i}"] for i in range(1, 7)],
      flush=True)

# ---- Part C: delay x gain map ----
delays = [0, 1, 2, 3, 4, 5]
alphas = [round(0.1 * i, 2) for i in range(1, 27)]
grid = {}
alpha_c = {}
for d in delays:
    row = {}
    for a in alphas:
        r = summarize("needy", SEEDS, sigma=0.10, alpha=a, delay=d)
        row[str(a)] = r["lock_rate"]
    grid[str(d)] = row
    stable = [a for a in alphas if row[str(a)] >= 0.50]
    alpha_c[str(d)] = max(stable) if stable else None
    print(f"C delay={d} alpha_c={alpha_c[str(d)]}", flush=True)
analytic = {str(d): 2 * float(np.sin(np.pi / (4 * d + 2)))
            for d in delays}
R["delay_gain"] = {"grid_lock": grid, "alpha_c_empirical": alpha_c,
                   "alpha_c_analytic": analytic}
vals = [alpha_c[str(d)] for d in delays]
R["D1"] = bool(all(v is not None for v in vals)
               and all(vals[i] > vals[i + 1]
                       for i in range(len(vals) - 1)))
R["D2"] = bool(all(alpha_c[str(d)] is not None
                   and abs(alpha_c[str(d)] - analytic[str(d)]) <= 0.2
                   for d in (0, 1, 2)))
R["D3"] = bool(all(grid[str(d)]["1.5"] <= 0.20 for d in (1, 2, 3, 4, 5)))

verdicts = {k: R[k] for k in ("A1", "A2", "A3", "A4",
                              "H1", "H2", "H3", "H4", "H5", "H6",
                              "D1", "D2", "D3")}
R["verdicts"] = verdicts
print("VERDICTS", verdicts)
with open("results_v0.2.0.json", "w") as f:
    json.dump(R, f, indent=1, default=float)
print("wrote results_v0.2.0.json")
