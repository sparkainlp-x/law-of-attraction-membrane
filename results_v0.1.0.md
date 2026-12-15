<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- Copyright (c) 2026 Jean-Francois Brisson (Spark AI NLP) -->

# Results v0.1.0 — Law-of-attraction membrane

Scored seeds 101-164 (64 paired); robustness 201-264
agrees on every claim verdict. Full numbers:
results_v0.1.0.json. Claims frozen in prereg_v0.1.0.md
before measuring. **5/8 PASS.**

## Primary parameters (N=64, kappa=0.5, sigma=0.10)

| strategy | lock | time-to-lock | energy | final err |
|---|---|---|---|---|
| needy (alpha=1.5) | 1.000 | 4 steps | 106.4 | 0.034 |
| focused (Kf=2) | 1.000 | 17.5 steps | 43.4 | 0.106 |
| grateful (as-if) | 1.000 | 0* | 0* | 0.264 |
| grateful init-only | 0.000 | — | 0 | 1.586 |
| grateful freq-only | 0.000 | — | 0 | 1.586 |
| focused+as-if | 1.000 | 0 | 42.1 | 0.106 |

*by construction (see prereg). Medians over seeds.

## Claim verdicts

- C1 lock ordering **FAIL**: all three lock 1.000 at
  primary parameters. Need at alpha=1.5 does not prevent
  arrival; it arrives fastest.
- C2 time-to-lock **FAIL**: needy 4 steps vs focused
  17.5. Gap-measuring with hard correction is the
  fastest controller in the stable regime.
- C3 energy **PASS**: focused 43.4 vs needy 106.4
  (2.45x less correction for the same lock).
- C4 final error **FAIL**: ordering inverted — needy
  0.034 < focused 0.106 < grateful 0.264. As-if drifts
  under noise with nothing correcting it.
- C5 critical gain **PASS**: needy lock 1.000 for
  alpha <= 1.9, 0.000 for alpha >= 2.1. At alpha=1.9
  time-to-lock already degrades to 61 steps and energy
  to 547. Above alpha_c=2: energy ~12,500, final error
  ~3.0 — total destruction, exactly Jean's "nothing
  happens", but only past twice-the-gap correction.
- C6 delay **PASS**: alpha=1.5 with 1-step measurement
  delay: lock 1.000 -> 0.000, energy 106 -> 5,429.
  Needing based on yesterday's gap is catastrophic at
  any delay >= 1 step.
- C7 shock fragility **PASS**: +1.5 rad shock at step
  1000: focused relocks 1.000 (11 steps), needy 1.000
  (3 steps), grateful 0.000 — never recovers.
- C8 noise drift **PASS**: sigma=1.0 final error
  grateful 1.566 (uniform) vs focused 0.428. Grateful
  already loses lock at sigma=0.3 (0.000) while needy
  and focused still lock 1.000.

## Where the prediction holds / breaks (sweeps)

- Gain: need works, fast and precise, until alpha_c=2,
  then annihilates. The law is a stability boundary,
  not a gradient.
- Delay: the real killer. Any measurement lag at hard
  gain destroys locking completely.
- Noise: as-if is the most fragile strategy; it needs
  a quiet world (sigma <= 0.1) and membrane coupling
  (kappa=0: grateful lock 0.000, final err 1.079;
  kappa>=0.5 holds the cluster together).
- Detuning: focused fails when mismatch exceeds its
  entrainment range (detune_sd=0.6: lock 0.234; 1.0:
  0.000); needy locks 1.000 throughout (energy rises
  97 -> 183). Grateful is immune only because detuning
  was deleted by definition.
- Coupling kappa=5 breaks needy (lock 0.000, energy
  2,553) — strong neighbours fight the kicks — while
  focused improves (energy 27.2).
- N in {8, 64, 256}: no qualitative change.
- Ablations: neither as-if ingredient alone does
  anything (init-only and freq-only both lock 0.000,
  final err ~1.59 = random). Focused+as-if ends
  identical to focused: the head start is transient,
  entrainment does the holding.

## Honest reading

In this toy, Jean's hypothesis is wrong as a gradient
and right as a boundary: wanting measured against the
gap is the fastest, most precise strategy — at 2.45x
the energy — until correction exceeds twice the gap or
the measurement lags, where it collapses totally.
As-if arrives free but cannot stay: noise, shock, or
isolation dissolve it. Focused entrainment is never
fastest or most precise; it is the cheapest robust
holder. Classical toy only; metaphor, no claim about
nature, consciousness, or manifestation.
