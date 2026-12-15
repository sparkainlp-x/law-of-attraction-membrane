<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.2.0 — Law-of-attraction membrane

Date: 2026-12-15. Frozen BEFORE measuring v0.2.0.
Jean's ask: "Find how 8/8". Integrity rule: the v0.1.0
claims C1-C8 and their bars are NOT moved, redefined,
or re-scored. v0.1.0 stays 5/8 at its primary
parameters forever. This version asks three new
questions: (a) in what regime, if any, do the ORIGINAL
C1-C8 all hold simultaneously; (b) does a hybrid
controller beat the three pure strategies on new
frozen claims; (c) what is the delay x gain stability
boundary alpha_c(delay).

Bars below are set from analytic structure of the
discrete map (proportional-control stability), not
from pilot runs. No v0.2.0 measurement was run before
this file was written. Scored seeds 101-164 (64
paired, same as v0.1.0); robustness seeds 201-264 for
the headline regime check. Classical toy simulation
only; metaphors only; no claim about nature,
consciousness, the universe, manifestation, or healing.

## Diagnosis being tested (why C1/C2/C4 failed)

Needy kick alpha*gap is a proportional controller on
the discrete map phi' = (1-alpha) phi + dt*(detune +
coupling) + noise. For alpha < 2 it is stable, and
alpha = 1 is one-step deadbeat: gap-measuring is
therefore the FASTEST and most PRECISE strategy in
the stable regime (C1/C2/C4 fail). Focused correction
is bounded (dt*Kf*sin <= 0.2 rad/step at Kf=2), so it
is slower and leaves steady-state error ~detune/Kf.
Grateful has no anchor: its mean phase random-walks
under noise, so final error grows with sigma and time
(C4 fails at sigma=0.10). Jean's prediction should
therefore hold only where need is UNSTABLE
(alpha > 2, or alpha above the delay-stability bound)
AND the world is quiet enough that unanchored as-if
drift stays below focused steady-state error.

## Part A — regime search for original 8/8

Regime axes (all else = v0.1.0 primary: N=64,
kappa=0.5, detune_sd=0.3, Kf=2, 2000 steps):
sigma in {0, 0.01, 0.02, 0.03, 0.05, 0.07, 0.10};
needy variant in {alpha=1.5 delay=0 (v0.1.0 control),
alpha=2.5 delay=0 (supercritical need),
alpha=1.5 delay=1 (need based on yesterday's gap)}.
At each cell, score ORIGINAL C1-C4 verbatim:
C1 grateful >= focused and focused - needy >= 0.05
(lock rates); C2 median ttl focused < needy, with
never-locked ttl censored at horizon 2000 (declared
here, before measuring; v0.1.0 had no censored case
at primary); C3 median energy focused < needy;
C4 median final err grateful < focused < needy.
Then, at any cell passing C1-C4, verify ORIGINAL
C5-C8 verbatim at that regime's sigma (C5 alpha sweep
{0.2,0.5,1.0,1.5,1.9,2.1,2.5,3.0}; C6 alpha=1.5
delay 0 vs 1; C7 shock +1.5 at step 1000; C8
sigma=1.0 final err grateful > focused).

- A1: At least one regime cell passes original
  C1-C4 simultaneously.
- A2: At the quietest such cell, original C5-C8 also
  pass — i.e. a simultaneous original 8/8 regime
  exists, with exact boundary conditions reported
  (sigma range, needy variant).
- A3: The control cell (alpha=1.5, delay=0) passes
  C1-C4 at NO sigma in the grid (need in its stable
  regime never satisfies Jean's prediction).
- A4: There is a sigma boundary sigma* in (0, 0.10)
  above which C4 fails for every needy variant
  (as-if drift beats focused precision only in a
  quiet world); report sigma* from the grid.

## Part B — hybrid controller, new frozen claims

Hybrid definition (frozen): as-if init phi(0)=0 with
detuning KEPT as drawn (honest: frequency mismatch
is real), entrainment holding dt*Kf_h*sin(-phi),
Kf_h=1.0, plus needy kick alpha_h * wrap(-phi_meas)
with alpha_h=0.5 applied only OUTSIDE a deadband
|wrap(phi_meas)| > 0.05 rad (no jitter-chasing inside
the band; phi_meas may be delayed). Energy counts
both corrections. Note hybrid ttl ~0 is partly by
construction (as-if init); its real tests are final
error, shock, noise, delay, energy.

- H1 Primary (sigma=0.10): hybrid lock >= 0.95 AND
  median final err < focused AND < grateful.
- H2 Shock (+1.5 at 1000, sigma=0.10): hybrid relock
  >= 0.80 AND median relock ttl <= focused relock ttl.
- H3 Noise (sigma=1.0): hybrid median final err <
  grateful AND hybrid lock >= focused lock.
- H4 Delay: hybrid with kick-measurement delay=2
  locks >= 0.80 at primary sigma, while needy
  alpha=1.5 delay=2 locks <= 0.20. (alpha_h=0.5 is
  inside the delay-2 stability bound ~0.618.)
- H5 Energy primary: hybrid median energy < 0.7 x
  needy median energy. (Vs focused: reported, no bar.)
- H6 Deadband ablation: hybrid with deadband=0 has
  median energy >= hybrid with deadband=0.05 at
  primary (deadband saves jitter energy), lock equal
  within 0.05.

## Part C — delay x gain stability map

Needy only, sigma=0.10, delay in {0,1,2,3,4,5},
alpha in 0.1..2.6 step 0.1, 64 paired seeds.
Empirical alpha_c(delay) = largest alpha with lock
rate >= 0.50. Analytic prediction for the scalar
delayed map phi' = phi - alpha*phi_{t-delay}:
alpha_c = 2*sin(pi/(4*delay+2)) — delay 0: 2.0,
1: 1.0, 2: 0.618, 3: 0.445, 4: 0.347, 5: 0.284.
Coupling/detuning/noise may shift it; that shift is
the measurement.

- D1: Empirical alpha_c(delay) is strictly decreasing
  in delay.
- D2: Empirical alpha_c within +/-0.2 of analytic
  for delay in {0,1,2} (grid resolution 0.1).
- D3: At delay >= 1, alpha=1.5 (v0.1.0 primary gain)
  lock <= 0.20 for every delay in {1,2,3,4,5}.

Thresholds never moved after measuring. FAILs stay.
