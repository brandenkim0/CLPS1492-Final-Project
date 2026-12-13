# Theta "noise" in `hip.noise.go`: implementation notes

## Summary

The noise is a **random phase shift (timing jitter) of the CA1 theta gate**, drawn once per trial and applied only on **AC training trials**. It slides the whole cosine gate earlier or later within the trial. It does **not** add noise to the gate value from cycle to cycle, so the window stays smooth within a trial.

## Mechanism

| Step | Where | What happens |
|---|---|---|
| Parameter | `Config.ThetaJitterCA1` (line 191) | Maximum shift in cycles. Default 0, which means off. |
| Draw | `ApplyInputs` (lines 663–668) | At the start of each trial, `shift = 0`. If the mode is Train and the lowercased trial name contains `"ac"`, then `shift = U(−max, +max)` from Go's global `math/rand`, which is reseeded each run. |
| Store | `ss.thetaCA1Shift` | Holds the shift for the current trial. |
| Apply | `thetaUpdate` → `thetaEC(cycle, k, shift)` (lines 477–489, 523) | The gate is computed as `0.5·(1 + cos(2π·(cycle − shift)/100))`, optionally tanh-sharpened. A positive shift delays the cycle; the cosine repeats every 100 cycles, so the shifted wave wraps around the trial. |
| Targets | lines 532–533 | ECin→CA1 `Abs = ec`, CA3→CA1 `Abs = 1 − ec`. Both pathways shift together and still sum to 1. |

## What is not jittered

- **DG→CA3 gate:** `thetaDG` calls `thetaEC(cycle, k, 0)`, so this gate never shifts.
- **Learning snapshots:** ActQ1 at cycle 25, ActM at 75, and ActP at the end of the trial all stay fixed.
- **ECout plus-phase clamp:** still applied at cycle 75.
- **AB training and all testing:** the shift is always 0.

The manipulation therefore puts CA1's input gating out of step with the fixed learning-snapshot and clamp times, during AC learning only.

## Caveats

1. **No effect under discrete theta.** `thetaEC` returns the on/off switch whenever `k < 0` and ignores the shift. With the default `ThetaKCA1 = -1`, jitter does nothing. It only acts when `ThetaKCA1 ≥ 0` (cosine or tanh-sharpened cosine).
2. **A random number is drawn even when jitter is 0.** On AC trials, `rand.Float32()` is called and then multiplied by 0. If anything else draws from the global `rand` stream, this could change those draws. This has not been checked; network weights use the separate `Net.Rand`.
3. **Name-based trial detection.** AC trials are found by the substring `"ac"`, which would misfire if an AB or lure trial name ever contained it.
4. **Misleading comment.** The comment on the field (line 272) says the shift is "used in the next trial". It is actually set and used within the current trial.
5. **Separate copy.** `hip.noise.go` sits at the repo root and is a separate copy from `ch7/hip/hip.go`. It does not have that file's XCal/MTau changes wired in.

## Not implemented: amplitude noise on the window

Noise *on top of* the gate value is not implemented. A possible version would add `ec = clamp(thetaEC(...) + σ·ε, 0, 1)` each cycle, with ε either white or low-pass filtered. Unlike the phase jitter, this would also work under discrete theta.
