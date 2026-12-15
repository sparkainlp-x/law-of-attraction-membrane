# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP)
import numpy as np
from attraction import wrap, simulate, lock_stats, summarize

SEEDS = list(range(101, 117))


def test_wrap():
    assert abs(wrap(np.pi) - (-np.pi)) < 1e-12 or abs(wrap(np.pi) - np.pi) < 1e-12
    assert abs(wrap(0.3) - 0.3) < 1e-12
    assert abs(wrap(3 * np.pi) - (-np.pi)) < 1e-9 or abs(wrap(3 * np.pi) - np.pi) < 1e-9


def test_grateful_starts_locked_zero_energy():
    out = simulate("grateful", SEEDS, sigma=0.0)
    assert out["hist"][:, 0].max() == 0.0
    assert out["energy"].max() == 0.0


def test_paired_determinism():
    a = simulate("focused", SEEDS)
    b = simulate("focused", SEEDS)
    assert np.allclose(a["hist"], b["hist"])


def test_needy_high_gain_diverges():
    # alpha > 2: discrete map unstable, must not lock (no noise)
    r = summarize("needy", SEEDS, alpha=2.5, sigma=0.0)
    assert r["lock_rate"] < 0.2


def test_needy_moderate_gain_locks():
    r = summarize("needy", SEEDS, alpha=0.5, sigma=0.0)
    assert r["lock_rate"] > 0.8


def test_focused_locks_no_noise():
    r = summarize("focused", SEEDS, sigma=0.0)
    assert r["lock_rate"] > 0.8


def test_lock_stats_sustain():
    hist = np.full((2, 300), 0.5)
    hist[0, 50:] = 0.1
    locked, ttl = lock_stats(hist)
    assert locked[0] and ttl[0] == 50
    assert not locked[1] and ttl[1] == -1


def test_hybrid_locks_and_recovers():
    r = summarize("hybrid", SEEDS, alpha=0.5, kf=1.0, deadband=0.05,
                  shock_step=1000)
    assert r["lock_rate"] > 0.8
    assert r["relock_rate"] > 0.8


def test_hybrid_delay2_stable_needy_not():
    h = summarize("hybrid", SEEDS, alpha=0.5, kf=1.0, delay=2)
    n = summarize("needy", SEEDS, alpha=1.5, delay=2)
    assert h["lock_rate"] > n["lock_rate"]


def test_censored_ttl_at_horizon():
    r = summarize("needy", SEEDS, alpha=2.5, sigma=0.0)
    assert r["ttl_median_censored"] == 2000


def test_shock_displaces_grateful():
    out = simulate("grateful", SEEDS, sigma=0.0, shock_step=1000)
    # after shock, error stays ~1.5 (no correction, no detuning)
    assert np.median(out["hist"][:, -1]) > 1.0
