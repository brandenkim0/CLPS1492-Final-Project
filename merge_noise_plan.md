# Plan: merge the theta-jitter (noise) code into `ch7/hip/hip.go`

## Ground rules

- Port Lorine's jitter **exactly as written**. Change only what is needed for it to work alongside the newer `hip.go` features.
- Two agreed exceptions, both of which leave every jitter > 0 training run identical to Lorine's code:
  1. Guard the random draw with `if maxShift > 0`, so jitter 0 consumes no random numbers and matches the current `hip.go`.
  2. Reset the shift for pattern logging, so AC shifts don't leak into the probes.

## 0. Where things stand

- `hip.noise.go` (repo root, committed in 2cc1c45) is an older copy of `ch7/hip/hip.go` with the jitter added.
- `ch7/hip/hip.go` has since gained `MinusCycleQ1`/`MinusCycleM` (`ConfigMinusSnapshots`) and `LogPatterns` (`ConfigPatternLog`). These changes are **uncommitted**.
- The XCal/MTau code is the same in both files.

## 1. Git workflow

1. On `main`: commit the current `hip.go` and results as they are (the snapshot timing, pattern logging, MTau 99, CI plots). This is the known-good baseline.
2. Create a branch `merge-theta-jitter` from that commit.
3. On the branch, one commit per step below:
   - port the jitter (§2);
   - delete `hip.noise.go` (§4), only after §3 passes;
   - README note (§5).
4. Merge the branch into `main`, by a PR or a local fast-forward. A PR gives your group one diff to review against Lorine's file.

Each commit message ends with the attribution line. You push.

## 2. Port (in `ch7/hip/hip.go`)

| Piece | Source in `hip.noise.go` | Change |
|---|---|---|
| Config field | `ThetaJitterCA1 float32` (line 191) | Copy verbatim into `Config`, after `ThetaKCA1`. |
| Sim state | `thetaCA1Shift float32` (line 274) | Copy verbatim into `Sim`. |
| Gate | `thetaEC(cycle, k, phaseShift)` (lines 477–489) | Copy verbatim. `thetaDG` passes 0 and `thetaUpdate` passes `ss.thetaCA1Shift`, as in Lorine's file. |
| Draw | `ApplyInputs` (lines 663–668) | Copy verbatim, except `rand.Float32()` is called only `if maxShift > 0` (exception 1). |
| Pattern log | (none: `hip.go` only) | In `ss.logPatterns`, save `ss.thetaCA1Shift`, set it to 0 before `pls.ResetAndRun`, and restore it afterwards (exception 2). |

Nothing else changes. In particular, these stay as Lorine wrote them:

- discrete theta ignores the shift;
- only the CA1 gates move;
- the jitter applies to AC training trials only, detected by `"ac"` in the trial name;
- the draw uses the global `rand`.

## 3. Verification (before deleting `hip.noise.go`)

1. **Builds and runs:** `go build` succeeds, and the GUI sim starts.
2. **Jitter 0 = current `hip.go`:** rerun discrete snapshot, continuous snapshot and XCal MTau 90 at jitter 0 (n = 100). The CSVs must be byte-identical to the existing results.
3. **Jitter > 0 = Lorine's code:** run continuous theta at jitter 10 and 50, with the same seeds, through both the merged `hip.go` and `hip.noise.go`. Per-run AB/AC results must be identical. This holds only if the newer `hip.go` features are inactive at their defaults; they are (`ConfigMinusSnapshots` returns early at 25/75, and `LogPatterns` is off). The harness sets fields that `hip.noise.go` lacks (such as `MinusCycleQ1`), so the `hip.noise.go` side needs a trimmed copy of the harness that sets only the theta and jitter fields.
4. **Gate trace:** log the per-cycle CA1 gate on a few AC trials with jitter 25 and confirm the shift. Also check that AB and test trials have shift 0.
5. **Pattern log:** with `LogPatterns` on and jitter 25, the "init" probes match a jitter-0 run, and probes at later checkpoints are taken with shift 0.

Only if steps 1–5 pass: delete `hip.noise.go` in its own commit. It remains in git history at 2cc1c45.

## 4. Afterwards: harness option

- Add `HIP_JITTER` (a list, for example `0,10,25,50`) to the scratchpad `harness_test.go`. It sets `Config.ThetaJitterCA1` and is included in output CSV columns and filenames.
- Rebuild with `mkbuild_early.py`, which copies the repo `hip.go`.
- The harness lives outside the repo, so this is not a repo commit.

## 5. Note on discrete theta (README)

Add to the jitter section of `ch7/hip/README.md`:

> **Discrete theta is not jittered.** `thetaEC` returns the original on/off switch whenever `ThetaKCA1 < 0` and ignores the phase shift, so `ThetaJitterCA1` has no effect under discrete theta. Jitter only acts with `ThetaKCA1 ≥ 0` (cosine or tanh-sharpened cosine). Discrete-theta jitter results produced with this code would therefore equal the no-jitter results; any reported discrete jitter effect must come from a different implementation or setting.

Also worth confirming with Lorine how the discrete-jitter results on slides 12–14 were produced.

## 6. Then the experiment

- Runs: XCal × jitter {0, 10, 25, 50} × theta {discrete, continuous}, at a few MTau values (for example 10, 40, 75, 99), plus snapshot × jitter as the baseline. n = 100, paired by seed.
- Discrete cells will equal jitter 0 (see §5). They are still worth running once as a check.
