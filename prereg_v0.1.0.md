<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Preregistration v0.1.0 — Law-of-attraction membrane

Date: 2026-12-15. Frozen BEFORE measuring. Scored seeds
101-164 (64 paired seeds); robustness seeds 201-264.
No pilot runs were used to set the bars below; bars are
set from the analytic structure of the discrete map.

## Jean's brief (verbatim)

"How we can simulation of law of attraction. When you are
in needs and focus on a outcoms . Nothing happens"
"Yes + Do all logic for maximum scientific outcomes"

## Mapping (metaphors only)

Classical toy simulation only. No claim about nature,
consciousness, the universe, manifestation, or healing.
"Law of attraction", "need", "focus", "gratitude" are
names for three control strategies on a phase-oscillator
membrane; nothing more is asserted.

- Membrane: N = 64 phase oscillators on a ring, neighbour
  coupling kappa = 0.5 (mean of the two neighbours'
  sin of phase difference), dt = 0.1, 2000 steps.
- Target: a rotating phase; work in the rotating frame,
  phi_i = theta_i - theta_target, so the target is phi = 0.
  Detuning d_i ~ N(0, 0.3) per oscillator (natural
  frequency mismatch), noise sigma = 0.10 per sqrt(time).
- Needy: measures the gap every step and corrects hard
  in proportion to it: kick = alpha * wrap(-phi_i),
  primary alpha = 1.5 (corrects 150% of the measured
  gap), applied as a discrete kick each step.
- Focused: no gap measurement; sinusoidal entrainment
  coupling to the target: dphi += dt * Kf * sin(-phi_i),
  Kf = 2.0. Bounded correction, no magnitude reading.
- Grateful / as-if: phi_i(0) = 0 and d_i = 0 (already
  arrived, internal frequency already matched), no
  correction at all. NOTE: its time-to-lock (0) and
  energy (0) are true BY CONSTRUCTION; the non-trivial
  questions for this strategy are drift, final error,
  noise robustness, and shock recovery (C4, C7, C8).
  Ablations separate the two ingredients: init-only
  (phi0 = 0, detuning kept), freq-only (random phi0,
  d_i = 0), and focused+as-if (entrainment + phi0 = 0).
- Lock: mean |wrap(phi)| < 0.20 sustained 100 consecutive
  steps. Time-to-lock = first step of the first such
  window (censored at horizon if never). Energy = mean
  per-oscillator sum of |correction| in radians over the
  run. Final error = mean |wrap(phi)| averaged over the
  last 100 steps. Paired seeds: identical detuning,
  initial phases, and noise stream across strategies
  (grateful overrides init/detuning by definition).

## Frozen claims (primary parameters unless stated)

- C1 Lock success ordering: Grateful >= Focused and
  Focused exceeds Needy by >= 0.05. (Jean's prediction:
  need + outcome-focus -> nothing happens.)
- C2 Time-to-lock: median Focused < median Needy
  (non-trivial part; Grateful = 0 by construction).
- C3 Energy: median Focused < median Needy
  (Grateful = 0 by construction).
- C4 Final error: Grateful < Focused and Focused <
  Needy (medians).
- C5 Critical gain: Needy lock success >= 0.80 for
  alpha <= 1.5 and < 0.20 for alpha > 2.0, over alpha in
  {0.2, 0.5, 1.0, 1.5, 1.9, 2.1, 2.5, 3.0}. (Discrete-map
  stability boundary alpha_c = 2.)
- C6 Delay kills need: at alpha = 1.5, a 1-step
  measurement delay drops Needy lock success by >= 0.30
  vs delay 0. (Delayed map phi' = phi - alpha*phi_{t-1}
  is stable only for alpha < 1.)
- C7 As-if fragility: phase shock +1.5 rad to all
  oscillators at step 1000; relock rate within the
  remaining horizon: Focused >= 0.80, Grateful <= 0.20.
  (Prediction against the naive reading: as-if wins
  only while nothing disturbs it.)
- C8 Noise drift: at sigma = 1.0, Grateful final error
  exceeds Focused final error (medians), over sigma in
  {0, 0.1, 0.3, 0.6, 1.0}. (Uncorrected diffusion vs
  bounded entrainment.)

Sweeps also reported (no bars): coupling kappa in
{0, 0.5, 2, 5}, N in {8, 64, 256}, Kf in {0.5, 1, 2, 4},
detuning spread in {0.1, 0.3, 0.6, 1.0}, delay in
{0, 1, 2, 5, 10}, and the three grateful ablations.

Thresholds are never moved after measuring. FAILs stay.
