<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.2.0 — Law-of-attraction membrane

Jean asked: "Find how 8/8". No threshold was moved.
v0.1.0 stays **5/8** at its primary parameters.
v0.2.0 claims frozen in prereg_v0.2.0.md before
measuring: **13/13 PASS** (A1-A4, H1-H6, D1-D3),
64 paired seeds 101-164, robustness 201-264 agrees.
Numbers: results_v0.2.0.json. Classical toy only;
metaphors only.

## Why C1/C2/C4 failed (diagnosis)

Needy kick alpha*gap is a proportional controller on
phi' = (1-alpha)phi + dt*(detune+coupling) + noise.
Stable for alpha < 2, one-step deadbeat at alpha = 1:
in its stable regime gap-measuring is the fastest,
most precise strategy (ttl 4 vs 17.5, err 0.034 vs
0.106 at sigma=0.10) — so C1/C2 fail. Focused
correction is bounded (<=0.2 rad/step), leaving
steady-state err ~0.10. Grateful has no anchor; its
mean phase random-walks, final err ~2.64*sigma
(0.264 at sigma=0.10) — so C4 fails in a noisy world.
Jean's prediction needs TWO conditions at once:
need unstable, and world quiet.

## The honest 8/8 regime (original C1-C8, verbatim)

Original C1-C4 pass simultaneously iff need is
unstable AND sigma <= 0.03 on the grid
{0, 0.01, 0.02, 0.03, 0.05, 0.07, 0.10}:

- Unstable need, two ways: supercritical gain
  alpha=2.5 (correct 2.5x the gap), or delayed need
  alpha=1.5 with 1-step measurement delay. Both:
  lock 0.000, ttl censored 2000, energy 12,202 /
  5,430, final err 2.442 / 1.811 at sigma=0.03.
- Quiet world: grateful err 0.000/0.026/0.053/0.079
  at sigma 0/0.01/0.02/0.03 < focused 0.099; at
  sigma=0.05 grateful 0.132 > focused 0.100 and C4
  fails for every variant. Boundary sigma* in
  (0.03, 0.05), ~0.038 by linear interpolation of
  err ~2.64*sigma vs focused ~0.099.
- Control need (alpha=1.5, delay=0) passes C1-C4 at
  NO sigma (A3 PASS): stable need never satisfies
  the prediction, at any quietness.
- At sigma=0.03, original C5-C8 also pass verbatim
  (A2 PASS): C5 lock 1.000 alpha<=1.9, 0.000
  alpha>=2.1; C6 delay drop 1.000->0.000; C7 relock
  focused 1.000, grateful 0.000; C8 sigma=1 err
  grateful 1.566 > focused 0.428. Robustness seeds
  201-264: C1-C8 all pass again.

So: **original 8/8 holds exactly in the regime
{alpha > 2 or alpha above delay bound} x
{sigma <~ 0.038}** — desperate or yesterday-based
need, in a quiet world. Outside it, 5/8 stands.

## Hybrid controller (H1-H6, all PASS)

As-if init (detuning kept) + entrainment Kf_h=1.0 +
needy kick alpha_h=0.5 outside deadband 0.05 rad.

| test | hybrid | focused | grateful | needy |
|---|---|---|---|---|
| primary lock / err / energy | 1.000 / 0.051 / 48.1 | 1.000 / 0.106 / 43.4 | 1.000 / 0.264 / 0 | 1.000 / 0.034 / 106.4 |
| shock relock / ttl | 1.000 / 3 | 1.000 / 11 | 0.000 / — | 1.000 / 3 |
| sigma=1 err (lock) | 0.274 (0.000) | 0.428 (0.000) | 1.566 (0.000) | — |
| delay=2 lock / err | 1.000 / 0.064 | — | — | 0.000 / 1.559 |

Hybrid is second-most precise (err 0.051, half of
focused, behind stable needy's 0.034) at 45% of
needy energy — but 11% MORE energy than focused
(48.1 vs 43.4; reported, no bar was set). It
relocks from shock as fast as needy (3 vs focused
11), holds best under extreme noise (err 0.274,
though nothing locks at sigma=1), and survives
delay=2 where needy annihilates (energy 4,683).
Deadband saves energy 54.6 -> 48.1 at small
precision cost (err 0.046 -> 0.051). Hybrid ttl=0
is partly by construction (as-if init).

## Delay x gain stability map (D1-D3, all PASS)

Empirical alpha_c(delay), largest alpha (0.1 grid)
with lock >= 0.50 at sigma=0.10, vs analytic
2*sin(pi/(4*delay+2)):

| delay | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| empirical alpha_c | 1.9 | 0.9 | 0.6 | 0.4 | 0.3 | 0.2 |
| analytic | 2.000 | 1.000 | 0.618 | 0.445 | 0.347 | 0.285 |

Strictly decreasing; within one grid step (0.1) of
analytic everywhere — coupling/detuning/noise shift
the scalar boundary by less than grid resolution.
Alpha=1.5 locks 0.000 at every delay >= 1.

## Corrected law (toy statement)

Need is a proportional controller: fastest and most
precise inside its stability boundary
alpha < 2*sin(pi/(4*delay+2)), at ~2.45x the energy
of resonance; past that boundary — correcting more
than the delay allows, or needing from yesterday's
gap — it annihilates arrival completely. As-if
gratitude is most precise only in a quiet world
(sigma <~ 0.038 here) and cannot stay or recover
alone. Resonance is the cheapest robust holder.
The hybrid — arrive as-if, hold by resonance,
correct gently only outside a deadband — keeps
most of need's precision and shock speed at under
half its energy, and survives delay that kills need.
