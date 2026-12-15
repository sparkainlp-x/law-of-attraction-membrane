<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# law-of-attraction-membrane

Classical Kuramoto toy: three control strategies toward a
target phase on a 64-oscillator ring membrane, named for
Jean's hypothesis (2026-12-15): "When you are in needs
and focus on a outcoms. Nothing happens."

- **Needy** — measures the gap to target every step,
  corrects hard in proportion (kick = alpha * gap).
- **Focused** — no gap measurement; sinusoidal
  entrainment coupling to the target.
- **Grateful / as-if** — starts already arrived
  (phase = target, frequency matched), no correction.

Metaphors only. No claim about nature, consciousness,
the universe, manifestation, or healing.

## v0.1.0 results (64 paired seeds, robustness agrees; 5/8 claims PASS)

At primary parameters all three lock (1.000). Needy is
fastest (4 steps vs focused 17.5) and most precise
(final error 0.034 vs 0.106) — Jean's prediction FAILS
as a gradient (C1, C2, C4 FAIL) — but spends 2.45x the
energy (106.4 vs 43.4, C3 PASS). The prediction holds
as a **stability boundary**: needy lock collapses
1.000 -> 0.000 past critical gain alpha_c = 2 (correct
more than twice the gap and nothing arrives, energy
~12,500; C5 PASS), and a single step of measurement
delay at hard gain destroys locking entirely (C6 PASS).
As-if arrives free (by construction) but cannot stay:
final error 0.264 under mild noise, lock lost at
sigma = 0.3, zero recovery from a phase shock while
focused relocks in 11 steps (C7, C8 PASS), and it needs
membrane coupling to hold together at all (kappa = 0:
lock 0.000). Neither as-if ingredient alone works
(init-only and freq-only ablations both lock 0.000).
Focused entrainment is never fastest or most precise;
it is the cheapest robust holder, failing only when
frequency mismatch exceeds its entrainment range.

Full verdicts, sweeps (gain, delay, noise, coupling, N,
entrainment strength, detuning): results_v0.1.0.md.
Claims frozen before measuring: prereg_v0.1.0.md.
Numbers: results_v0.1.0.json.

## v0.2.0 — where 8/8 honestly lives (13/13 new claims PASS)

Jean asked "Find how 8/8". No threshold moved;
v0.1.0 stays 5/8 at primary parameters. Diagnosis:
needy is a proportional controller, stable and
near-deadbeat for alpha < 2, so it beats bounded
entrainment on speed/precision (C1/C2 fail), and
unanchored as-if drift (~2.64*sigma) beats focused
precision only in a quiet world (C4 fails at
sigma=0.10). Original C1-C8 all hold simultaneously
exactly in the regime **unstable need** (alpha > 2,
or alpha=1.5 with >=1-step measurement delay; lock
0.000) **x quiet world** (sigma <= 0.03 on grid,
boundary sigma* ~0.038; at sigma=0.05 C4 fails for
every variant). Stable need passes C1-C4 at no
sigma. Robustness seeds agree on full 8/8 at
sigma=0.03.

Hybrid controller (as-if init, detuning kept +
entrainment Kf=1 + needy kick alpha=0.5 outside
0.05 rad deadband): lock 1.000, err 0.051 (half of
focused 0.106; stable needy 0.034), energy 48.1
(45% of needy, 11% above focused), shock relock
3 steps (focused 11), best err at sigma=1 (0.274;
nothing locks), survives delay=2 (lock 1.000)
where needy annihilates. Delay x gain map:
empirical alpha_c = 1.9/0.9/0.6/0.4/0.3/0.2 for
delay 0-5, within one 0.1 grid step of analytic
2*sin(pi/(4*delay+2)) everywhere.

Detail: results_v0.2.0.md; claims frozen first in
prereg_v0.2.0.md; numbers results_v0.2.0.json.

## Run

```
~/workspace/.py311/bin/python3.11 -m pytest -q   # 11 tests
~/workspace/.py311/bin/python3.11 run_v010.py    # ~75 s
~/workspace/.py311/bin/python3.11 run_v020.py    # ~4.5 min
```

## Honest limits

Toy discrete-time controllers on a ring; "energy" is
summed correction radians, not physical energy. Grateful
time-to-lock and energy are zero by construction — its
real tests are drift and shock recovery. Lock threshold
(mean |phase error| < 0.20 sustained 100 steps) frozen
in prereg. Nothing here measures attraction, intention,
or any real-world outcome.

## Next by value

v0.3.0 candidates: hybrid gain/deadband Pareto sweep
(energy vs precision vs delay margin); sigma*
boundary as function of horizon and N (as-if drift
scaling); moving-target tracking (target frequency
steps) where as-if init advantage should vanish.
