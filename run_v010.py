# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Score prereg_v0.1.0 claims C1-C8 + sweeps. Writes results JSON."""
import json
from attraction import summarize

SCORED = list(range(101, 165))
ROBUST = list(range(201, 265))


def main():
    R = {}
    for label, seeds in (("scored", SCORED), ("robustness", ROBUST)):
        R[label] = {s: summarize(s, seeds) for s in
                    ("needy", "focused", "grateful",
                     "grateful_init", "grateful_freq", "focused_asif")}
        R[label]["shock"] = {s: summarize(s, seeds, shock_step=1000)
                             for s in ("needy", "focused", "grateful")}
    # sweeps on scored seeds
    R["sweep_alpha"] = {str(a): summarize("needy", SCORED, alpha=a)
                        for a in (0.2, 0.5, 1.0, 1.5, 1.9, 2.1, 2.5, 3.0)}
    R["sweep_delay"] = {str(d): summarize("needy", SCORED, delay=d)
                        for d in (0, 1, 2, 5, 10)}
    R["sweep_sigma"] = {str(sg): {s: summarize(s, SCORED, sigma=sg)
                                  for s in ("needy", "focused", "grateful")}
                        for sg in (0.0, 0.1, 0.3, 0.6, 1.0)}
    R["sweep_kappa"] = {str(k): {s: summarize(s, SCORED, kappa=k)
                                 for s in ("needy", "focused", "grateful")}
                        for k in (0.0, 0.5, 2.0, 5.0)}
    R["sweep_n"] = {str(n): {s: summarize(s, SCORED, n=n)
                             for s in ("needy", "focused", "grateful")}
                    for n in (8, 64, 256)}
    R["sweep_kf"] = {str(k): summarize("focused", SCORED, kf=k)
                     for k in (0.5, 1.0, 2.0, 4.0)}
    R["sweep_detune"] = {str(d): {s: summarize(s, SCORED, detune_sd=d)
                                  for s in ("needy", "focused", "grateful")}
                         for d in (0.1, 0.3, 0.6, 1.0)}

    def score(Rx):
        n, f, g = Rx["needy"], Rx["focused"], Rx["grateful"]
        sh = Rx["shock"]
        return {
            "C1_lock_ordering": bool(g["lock_rate"] >= f["lock_rate"]
                                     and f["lock_rate"] - n["lock_rate"] >= 0.05),
            "C2_ttl_focused_lt_needy": bool(
                f["ttl_median_locked"] is not None
                and n["ttl_median_locked"] is not None
                and f["ttl_median_locked"] < n["ttl_median_locked"]),
            "C3_energy_focused_lt_needy": bool(f["energy_median"] < n["energy_median"]),
            "C4_final_err_ordering": bool(g["final_err_median"] < f["final_err_median"]
                                          < n["final_err_median"]),
            "C7_shock_fragility": bool(sh["focused"]["relock_rate"] >= 0.80
                                       and sh["grateful"]["relock_rate"] <= 0.20),
        }
    claims = score(R["scored"])
    a = R["sweep_alpha"]
    claims["C5_critical_gain"] = bool(
        all(a[str(x)]["lock_rate"] >= 0.80 for x in (0.2, 0.5, 1.0, 1.5))
        and all(a[str(x)]["lock_rate"] < 0.20 for x in (2.1, 2.5, 3.0)))
    d = R["sweep_delay"]
    claims["C6_delay_kills_need"] = bool(
        d["0"]["lock_rate"] - d["1"]["lock_rate"] >= 0.30)
    sg = R["sweep_sigma"]["1.0"]
    claims["C8_noise_drift"] = bool(
        sg["grateful"]["final_err_median"] > sg["focused"]["final_err_median"])
    R["claims_scored"] = claims
    R["claims_robustness_C1C2C3C4C7"] = score(R["robustness"])
    with open("results_v0.1.0.json", "w") as fh:
        json.dump(R, fh, indent=2)
    print(json.dumps(claims, indent=2))
    print("robustness:", json.dumps(R["claims_robustness_C1C2C3C4C7"]))
    for label in ("scored", "robustness"):
        for s in ("needy", "focused", "grateful", "grateful_init",
                   "grateful_freq", "focused_asif"):
            r = R[label][s]
            print(label, s, "lock", round(r["lock_rate"], 3),
                  "ttl", r["ttl_median_locked"],
                  "energy", round(r["energy_median"], 2),
                  "final_err", round(r["final_err_median"], 4))
        for s in ("needy", "focused", "grateful"):
            r = R[label]["shock"][s]
            print(label, "shock", s, "relock", round(r["relock_rate"], 3),
                  "relock_ttl", r["relock_ttl_median"])


if __name__ == "__main__":
    main()
