# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
"""Law-of-attraction membrane: three control strategies on a
Kuramoto-style phase-oscillator ring, in the target's rotating
frame (target phase phi = 0).

Strategies (metaphor names only; classical toy simulation):
  needy    -- measures gap wrap(-phi) each step, kicks alpha*gap
  focused  -- sinusoidal entrainment dt*Kf*sin(-phi), no gap read
  grateful -- phi0 = 0, detuning 0, no correction (as-if arrived)
Ablations: grateful_init (phi0=0 only), grateful_freq (d=0 only),
focused_asif (entrainment + phi0=0).
v0.2.0 hybrid: as-if init phi0=0 (detuning kept) + entrainment
dt*kf*sin(-phi) + needy kick alpha*wrap(-phi_meas) only outside
deadband |wrap(phi_meas)| > deadband; phi_meas may be delayed.
"""
import numpy as np

STRATEGIES = ("needy", "focused", "grateful",
              "grateful_init", "grateful_freq", "focused_asif",
              "hybrid")


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def simulate(strategy, seeds, n=64, steps=2000, dt=0.1, kappa=0.5,
             detune_sd=0.3, sigma=0.10, alpha=1.5, kf=2.0, delay=0,
             shock_step=None, shock_size=1.5, deadband=0.05):
    """Vectorized over seeds. Paired: same detuning/init/noise
    stream for every strategy given the same seed list.
    Returns dict of per-seed arrays."""
    seeds = list(seeds)
    s = len(seeds)
    phi = np.empty((s, n))
    detune = np.empty((s, n))
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        phi[i] = rng.uniform(-np.pi, np.pi, n)
        detune[i] = rng.normal(0.0, detune_sd, n)
    if strategy in ("grateful", "grateful_init", "focused_asif",
                    "hybrid"):
        phi[:] = 0.0
    if strategy in ("grateful", "grateful_freq"):
        detune[:] = 0.0
    noise_rng = np.random.default_rng(987654)
    # paired noise: regenerate identical stream per strategy by
    # seeding from the seed list itself
    noise_rng = np.random.default_rng(seeds[0] * 100003 + len(seeds))

    hist = np.empty((s, steps))          # mean |wrap(phi)|
    energy = np.zeros(s)
    # delay buffer of past phi snapshots (for needy)
    buf = [phi.copy() for _ in range(delay + 1)]
    for t in range(steps):
        if shock_step is not None and t == shock_step:
            phi = phi + shock_size
            buf = [phi.copy() for _ in range(delay + 1)]
        hist[:, t] = np.mean(np.abs(wrap(phi)), axis=1)
        # membrane coupling (ring neighbours)
        left = np.roll(phi, 1, axis=1)
        right = np.roll(phi, -1, axis=1)
        coup = kappa * 0.5 * (np.sin(left - phi) + np.sin(right - phi))
        dphi = dt * (detune + coup)
        if sigma > 0:
            dphi = dphi + sigma * np.sqrt(dt) * noise_rng.standard_normal((s, n))
        else:
            noise_rng.standard_normal((s, n))  # keep stream aligned
        if strategy == "needy":
            measured = buf[0]
            kick = alpha * wrap(-measured)
            dphi = dphi + kick
            energy += np.mean(np.abs(kick), axis=1)
        elif strategy in ("focused", "focused_asif"):
            corr = dt * kf * np.sin(-phi)
            dphi = dphi + corr
            energy += np.mean(np.abs(corr), axis=1)
        elif strategy == "hybrid":
            corr = dt * kf * np.sin(-phi)
            measured = buf[0]
            gap = wrap(-measured)
            kick = np.where(np.abs(gap) > deadband,
                            alpha * gap, 0.0)
            dphi = dphi + corr + kick
            energy += np.mean(np.abs(corr) + np.abs(kick), axis=1)
        phi = phi + dphi
        if delay > 0:
            buf = buf[1:] + [phi.copy()]
        else:
            buf = [phi.copy()]
    return {"hist": hist, "energy": energy, "phi_final": wrap(phi)}


def lock_stats(hist, thresh=0.20, sustain=100, start=0):
    """Per-seed (locked bool, time-to-lock step or None).
    Lock window must start at >= start."""
    s, steps = hist.shape
    below = (hist < thresh).astype(np.int32)
    # window sums via cumsum
    cs = np.concatenate([np.zeros((s, 1), dtype=np.int32),
                         np.cumsum(below, axis=1)], axis=1)
    win = cs[:, sustain:] - cs[:, :-sustain]  # win[:,k]: steps k..k+sustain-1
    locked = np.zeros(s, dtype=bool)
    ttl = np.full(s, -1, dtype=int)
    for i in range(s):
        idx = np.flatnonzero(win[i, start:] == sustain)
        if len(idx):
            locked[i] = True
            ttl[i] = start + idx[0]
    return locked, ttl


def summarize(strategy, seeds, **kw):
    out = simulate(strategy, seeds, **kw)
    hist = out["hist"]
    locked, ttl = lock_stats(hist)
    res = {
        "strategy": strategy,
        "lock_rate": float(np.mean(locked)),
        "ttl_median_locked": (float(np.median(ttl[locked]))
                              if locked.any() else None),
        # v0.2.0: never-locked censored at horizon (prereg)
        "ttl_median_censored": float(np.median(
            np.where(locked, ttl, hist.shape[1]))),
        "energy_median": float(np.median(out["energy"])),
        "final_err_median": float(np.median(np.mean(hist[:, -100:], axis=1))),
    }
    if kw.get("shock_step") is not None:
        relocked, rttl = lock_stats(hist, start=kw["shock_step"] + 1)
        res["relock_rate"] = float(np.mean(relocked))
        res["relock_ttl_median"] = (float(np.median(rttl[relocked] - kw["shock_step"]))
                                    if relocked.any() else None)
    return res
