# Representational similarity (RSA): AB vs AC patterns

The interpretation is left to Drakeson; the findings below are observations. Design questions, decisions and defaults are in `QUESTIONS.md`.

**How to read the separation score:** separation = same-A similarity − baseline. A **higher** score means AB and AC are **less** separated. The score is 0 at baseline, and the plan counts a score below 0 at End as H2 (repulsion).

## Design

- **Conditions:** 11, with 100 runs each. They are C1–C5 from the plan, XCal MTau 40, and snapshots timed to match XCal: ActQ1 = ActM = 38 for MTau 60, and 58 for MTau 40. "Cosine" means both gates are cosine (k = 0), and "discrete" means both are discrete. The optional conditions, snapshot cosine (78, 78) and XCal MTau 20, weren't run.
- **Timing match:** 38 and 58 come from the earlier snapshot grid (98 − MTau). The exact mean-lag matches would be 39 and 59. The pairs are matched on timing, not on retention.
- **Seeds:** seed = run index + 1, so runs are paired across conditions. The 10 items in each list are the same in every run.
- **Checkpoints:** Init (before training), Switch (just before AC training) and End (after AC training).
- **Cues:** the 10 AB and 10 AC test cues (A plus list context; the B/C slots are empty), with no learning.
- **Readouts:** activity after 25, 50, 75 and 99 cycles, plus the mean over cycles 25–74. **The mean over 25–74 is the headline readout** (the plan's default). Cycle 75 is the sim's recall readout.
- **Measures (within each network):**
  - Same-A: mean similarity of AB_i and AC_i.
  - Baseline: mean similarity of AB_i and AC_j, for i ≠ j.
  - Separation: same-A − baseline.
  - Change: End − Switch.
  - Within-list similarity: mean similarity of different items in the same list, for AB and AC separately.
- **Similarity:** Pearson correlation is the main measure. Cosine similarity and Euclidean distance are in the CSVs. For Euclidean distance, higher means *less* similar, so the sign of separation is flipped.
- **Statistics:** 95% t intervals across runs (n = 100). Comparisons are paired by seed. Correlation CIs use the Fisher z transform. **\* = the CI excludes 0. No CI is corrected for multiple comparisons.**

**Reproduction check:** all 1,100 runs with logging on match the logging-off runs exactly, in both behaviour and final weights. The logging-off runs match the earlier saved behavioural results run for run. Every activity value is finite, and every pattern similarity is defined.

## Results

### 1. CA3 separation, headline readout

![CA3 separation at Switch and End](rsa_separation.svg)

| Condition | AB retained | Init | Switch | End | End − Switch [95% CI] |
|---|---|---|---|---|---|
| Snapshot (25, 75), discrete (C1) | 0.634 | 0.077 | 0.213 | 0.159 | −0.054 [−0.060, −0.047]* |
| Snapshot (25, 75), cosine (C2) | 0.502 | 0.078 | 0.145 | 0.129 | −0.016 [−0.024, −0.009]* |
| Snapshot (25, 25), discrete (C3) | 0.726 | 0.077 | 0.225 | 0.154 | −0.072 [−0.079, −0.064]* |
| XCal 60, discrete (C4) | 0.720 | 0.077 | 0.319 | 0.293 | −0.026 [−0.037, −0.015]* |
| XCal 60, cosine (C5) | 0.696 | 0.078 | 0.345 | 0.305 | −0.040 [−0.054, −0.027]* |
| Snapshot (38, 38), discrete | 0.668 | 0.077 | 0.124 | 0.117 | −0.008 [−0.014, −0.001]* |
| Snapshot (38, 38), cosine | 0.495 | 0.078 | 0.128 | 0.117 | −0.011 [−0.017, −0.005]* |
| XCal 40, discrete | 0.726 | 0.077 | 0.264 | 0.233 | −0.031 [−0.039, −0.022]* |
| XCal 40, cosine | 0.657 | 0.078 | 0.277 | 0.247 | −0.030 [−0.040, −0.021]* |
| Snapshot (58, 58), discrete | 0.599 | 0.077 | 0.125 | 0.119 | −0.006 [−0.012, −0.000]* |
| Snapshot (58, 58), cosine | 0.577 | 0.078 | 0.131 | 0.123 | −0.007 [−0.013, −0.002]* |

For the same readout, the parts of the score and the within-list similarity are:

| Condition | Same-A: Switch → End | Baseline: Switch → End | Within AB, End | Within AC, End |
|---|---|---|---|---|
| Snapshot (25, 75), discrete (C1) | 0.248 → 0.164 | 0.035 → 0.005 | 0.125 | 0.118 |
| Snapshot (25, 75), cosine (C2) | 0.167 → 0.132 | 0.023 → 0.004 | 0.131 | 0.100 |
| Snapshot (25, 25), discrete (C3) | 0.265 → 0.158 | 0.040 → 0.004 | 0.127 | 0.116 |
| XCal 60, discrete (C4) | 0.335 → 0.281 | 0.017 → −0.012 | 0.057 | 0.026 |
| XCal 60, cosine (C5) | 0.347 → 0.285 | 0.002 → −0.020 | 0.035 | 0.010 |
| Snapshot (38, 38), discrete | 0.119 → 0.105 | −0.005 → −0.012 | 0.103 | 0.090 |
| Snapshot (38, 38), cosine | 0.128 → 0.105 | −0.000 → −0.011 | 0.105 | 0.084 |
| XCal 40, discrete | 0.290 → 0.233 | 0.027 → 0.000 | 0.078 | 0.041 |
| XCal 40, cosine | 0.292 → 0.239 | 0.014 → −0.008 | 0.057 | 0.024 |
| Snapshot (58, 58), discrete | 0.121 → 0.110 | −0.004 → −0.009 | 0.104 | 0.093 |
| Snapshot (58, 58), cosine | 0.127 → 0.114 | −0.004 → −0.009 | 0.100 | 0.087 |

- **Same-A never fell below baseline at End.** This holds for every run (0 of 1,100 below 0), in every layer and at every readout.
- **Same-A was already above baseline at Init,** before any training, in every condition.
- **At the headline readout, the score fell from Switch to End in all 11 conditions** (every CI excludes 0). In other words, AB and AC became more separated but stayed above baseline.
- **XCal has the highest scores (least separated) at both Switch and End.** At End, they are 0.23–0.31 for XCal and 0.12–0.16 for the snapshot conditions.

### 2. Which row of the H1/H2 table applies

The plan's table doesn't give statistical cutoffs, so I used these, in this order:
1. **H2:** the CI for End separation is below 0.
2. **No reliable change:** the CI for the same-A change (End − Switch) includes 0.
3. **H1:** same-A rises, and the CI for End separation is above 0.
4. **Not covered by the table:** same-A falls, and the CI for End separation is above 0. No condition fell outside these four rows.

Each cell shows the number of conditions (out of 11) as **H1 / no reliable change / not covered**. H2 is 0 everywhere.

| Layer | 25 | 50 | 75 | 99 | Mean 25–74 |
|---|---|---|---|---|---|
| CA3 | 5 / 4 / 2 | 0 / 2 / 9 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 |
| DG | 10 / 1 / 0 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 1 / 10 |
| CA1 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 |
| ECout | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 | 0 / 0 / 11 |

- **H1 only appears at cycle 25.** In CA3, that's all four XCal conditions plus snapshot (58, 58) cosine.
- **The most common result is the case the table doesn't cover:** same-A falls but stays above baseline.
- **Change in separation and change in same-A can differ.** In CA1 and ECout at the headline readout, separation rises for snapshot (38, 38) discrete and both snapshot (58, 58) conditions (CIs exclude 0), even though same-A falls. Baseline falls by more than same-A.

### 3. Effect of the readout

![CA3 separation by readout](rsa_readout.svg)

CA3 change in separation (End − Switch) at cycles 25 and 75:

| Condition | Cycle 25 | Cycle 75 |
|---|---|---|
| Snapshot (25, 75), discrete (C1) | −0.019 [−0.025, −0.014]* | −0.076 [−0.084, −0.067]* |
| Snapshot (25, 75), cosine (C2) | +0.007 [+0.002, +0.013]* | −0.032 [−0.042, −0.023]* |
| Snapshot (25, 25), discrete (C3) | −0.020 [−0.026, −0.015]* | −0.098 [−0.107, −0.088]* |
| XCal 60, discrete (C4) | +0.060 [+0.054, +0.066]* | −0.085 [−0.100, −0.069]* |
| XCal 60, cosine (C5) | +0.061 [+0.054, +0.068]* | −0.095 [−0.113, −0.076]* |
| Snapshot (38, 38), discrete | −0.001 [−0.003, +0.001] | −0.025 [−0.033, −0.017]* |
| Snapshot (38, 38), cosine | +0.002 [−0.002, +0.007] | −0.024 [−0.032, −0.016]* |
| XCal 40, discrete | +0.044 [+0.038, +0.049]* | −0.074 [−0.087, −0.062]* |
| XCal 40, cosine | +0.048 [+0.042, +0.054]* | −0.069 [−0.082, −0.057]* |
| Snapshot (58, 58), discrete | −0.000 [−0.003, +0.002] | −0.023 [−0.031, −0.016]* |
| Snapshot (58, 58), cosine | +0.006 [+0.002, +0.010]* | −0.024 [−0.032, −0.017]* |

- **For all four XCal conditions, the direction of change reverses with readout.** Separation rises at cycle 25 and falls at 50, 75, 99 and the mean over 25–74. Every CI excludes 0.

**Theta effect (section 6, item 4 of the plan):** paired difference in CA3 separation, cosine − discrete.

| Comparison | Checkpoint | 25 | 50 | 75 | 99 | Mean 25–74 |
|---|---|---|---|---|---|---|
| C2 − C1 (snapshot 25, 75) | Switch | −0.087* | −0.057* | −0.071* | −0.073* | −0.068* |
| C2 − C1 (snapshot 25, 75) | End | −0.061* | −0.030* | −0.028* | −0.029* | −0.031* |
| C5 − C4 (XCal 60) | Switch | +0.026* | +0.044* | +0.026* | +0.022* | +0.026* |
| C5 − C4 (XCal 60) | End | +0.027* | +0.008 | +0.016* | +0.018* | +0.013* |

- **The sign of the theta effect doesn't depend on the readout for either rule,** but it's opposite for the two rules. Cosine theta lowers the score (more separated) under the original snapshot rule and raises it (less separated) under XCal 60.
- **The XCal 60 effect is smaller.** Its only CI that includes 0 is at End, cycle 50.

### 4. Paired comparisons at End (CA3, headline readout)

| Comparison | Difference in separation [95% CI] |
|---|---|
| Snapshot (25, 75), cosine − C1 | −0.031 [−0.035, −0.026]* |
| Snapshot (25, 25), discrete − C1 | −0.005 [−0.009, −0.002]* |
| XCal 60, discrete − C1 | +0.133 [+0.125, +0.142]* |
| XCal 60, cosine − C1 | +0.146 [+0.136, +0.155]* |
| Snapshot (38, 38), discrete − C1 | −0.042 [−0.047, −0.037]* |
| Snapshot (38, 38), cosine − C1 | −0.042 [−0.048, −0.037]* |
| XCal 40, discrete − C1 | +0.074 [+0.067, +0.081]* |
| XCal 40, cosine − C1 | +0.088 [+0.080, +0.096]* |
| Snapshot (58, 58), discrete − C1 | −0.040 [−0.045, −0.035]* |
| Snapshot (58, 58), cosine − C1 | −0.036 [−0.041, −0.031]* |
| **XCal 60, discrete − Snapshot (38, 38), discrete** (matched) | +0.176 [+0.167, +0.184]* |
| **XCal 60, cosine − Snapshot (38, 38), cosine** (matched) | +0.188 [+0.178, +0.199]* |
| **XCal 40, discrete − Snapshot (58, 58), discrete** (matched) | +0.114 [+0.107, +0.121]* |
| **XCal 40, cosine − Snapshot (58, 58), cosine** (matched) | +0.124 [+0.115, +0.132]* |

- **XCal is less separated than its matched snapshot in all four pairs.** This holds at Switch and End, at every readout (every CI excludes 0). In all four pairs, XCal also has higher mean AB retention: 0.720 vs 0.668, 0.696 vs 0.495, 0.726 vs 0.599, 0.657 vs 0.577, in the same order as the table. These are differences in means; I didn't run a paired test on retention here.
- **C3, C4 and C5 retain AB about equally well but differ in separation.** Their AB retention is 0.73, 0.72 and 0.70, and their End scores are 0.154, 0.293 and 0.305.
- **C2 retains less than C1 but is more separated.** AB retention is 0.50 vs 0.63, and the End scores are 0.129 vs 0.159.
- **The other similarity measures agree.** Cosine similarity and Euclidean distance give the same direction for all 15 paired comparisons: the 14 above plus C5 − C4. Every CI excludes 0.

### 5. Separation and retention, run by run

![AB retained vs CA3 separation](rsa_vs_retention.svg)

These are correlations between AB retained and CA3 separation at End (headline readout). A **negative** r means runs with a lower score (more separated) retained more AB.

| Condition | r [95% CI] |
|---|---|
| Snapshot (25, 75), discrete (C1) | −0.27 [−0.44, −0.08]* |
| Snapshot (25, 75), cosine (C2) | −0.26 [−0.44, −0.07]* |
| Snapshot (25, 25), discrete (C3) | −0.21 [−0.39, −0.01]* |
| XCal 60, discrete (C4) | −0.36 [−0.52, −0.18]* |
| XCal 60, cosine (C5) | −0.36 [−0.52, −0.17]* |
| Snapshot (38, 38), discrete | −0.10 [−0.29, +0.10] |
| Snapshot (38, 38), cosine | −0.22 [−0.40, −0.03]* |
| XCal 40, discrete | −0.02 [−0.21, +0.18] |
| XCal 40, cosine | −0.30 [−0.47, −0.11]* |
| Snapshot (58, 58), discrete | −0.26 [−0.44, −0.07]* |
| Snapshot (58, 58), cosine | −0.09 [−0.28, +0.11] |
| **Pooled across conditions** (n = 1,100) | +0.15 [+0.09, +0.21]* |
| **Pooled after removing condition means** (n = 1,100) | −0.23 [−0.29, −0.18]* |

- **The pooled and within-condition correlations have opposite signs.** Within conditions, r is negative for all 11 at every CA3 readout. At the headline readout, 8 of 11 CIs exclude 0. The plain pooled r is positive at every CA3 readout. It mixes differences between conditions, such as XCal's high scores and fairly high retention, with differences between runs.
- **The second pooled row isn't in the plan.** I added it to separate those two sources. It subtracts each condition's mean from both variables first. The same 100 seeds are reused in every condition, so the 1,100 points aren't independent and **neither pooled CI is reliable**.
- **The pooled sign also depends on the layer** (headline readout):

| Layer | Pooled r | Pooled r after removing condition means |
|---|---|---|
| CA3 | +0.15 | −0.23 |
| DG | +0.16 | −0.16 |
| CA1 | −0.08 | −0.34 |
| ECout | −0.25 | −0.37 |

- **AC recall is too close to its maximum to test.** It was 1.0 in every run of 7 conditions, so r is undefined there. In the other 4, mean AC recall is 0.987–0.997, and every CA3 CI includes 0.

### 6. Other layers (headline readout)

![Separation by layer](rsa_layers.svg)

Each cell shows separation at Switch → End:

| Condition | CA3 | DG | CA1 | ECout |
|---|---|---|---|---|
| Snapshot (25, 75), discrete (C1) | 0.213 → 0.159 | 0.137 → 0.125 | 0.338 → 0.299 | 0.365 → 0.339 |
| Snapshot (25, 75), cosine (C2) | 0.145 → 0.129 | 0.142 → 0.135 | 0.306 → 0.296 | 0.338 → 0.335 |
| Snapshot (25, 25), discrete (C3) | 0.225 → 0.154 | 0.150 → 0.118 | 0.307 → 0.260 | 0.349 → 0.311 |
| XCal 60, discrete (C4) | 0.319 → 0.293 | 0.300 → 0.312 | 0.431 → 0.361 | 0.417 → 0.356 |
| XCal 60, cosine (C5) | 0.345 → 0.305 | 0.325 → 0.328 | 0.447 → 0.355 | 0.435 → 0.354 |
| Snapshot (38, 38), discrete | 0.124 → 0.117 | 0.137 → 0.127 | 0.260 → 0.293 | 0.303 → 0.334 |
| Snapshot (38, 38), cosine | 0.128 → 0.117 | 0.149 → 0.136 | 0.294 → 0.294 | 0.325 → 0.330 |
| XCal 40, discrete | 0.264 → 0.233 | 0.260 → 0.253 | 0.361 → 0.328 | 0.360 → 0.341 |
| XCal 40, cosine | 0.277 → 0.247 | 0.280 → 0.269 | 0.365 → 0.328 | 0.366 → 0.341 |
| Snapshot (58, 58), discrete | 0.125 → 0.119 | 0.137 → 0.127 | 0.262 → 0.299 | 0.303 → 0.336 |
| Snapshot (58, 58), cosine | 0.131 → 0.123 | 0.143 → 0.132 | 0.283 → 0.295 | 0.312 → 0.332 |

- **The gap between XCal and the snapshot conditions is also large in DG.** The End scores are 0.25–0.33 for XCal and 0.12–0.14 for the snapshot conditions. In CA1, and especially ECout, the conditions are closer together at End.

## Caveats

- **The cues already overlap.** AB and AC cues with the same A correlate 0.334 at the input, compared with 0.010 for different As. To fall below baseline, a layer would have to overcome that shared input.
- **AC is untrained at Switch.** Its cue is a familiar A in a new context, so it may call up the AB pattern. A drop from Switch to End could come from AC being learned, with or without active repulsion. These measures can't separate the two.
- **The cutoff affects some Switch patterns.** These runs had `firstPerfect = 10`, which includes any that first got AB perfect at exactly epoch 10: Snapshot (25, 75), cosine: 18, Snapshot (25, 25), discrete: 2, Snapshot (38, 38), discrete: 12, Snapshot (38, 38), cosine: 38, Snapshot (58, 58), discrete: 18, Snapshot (58, 58), cosine: 17. The other conditions had none. All runs are included.
- **The correlations don't show cause.** Retention and similarity both come from the same trained weights, and conditions also differ in how long they train.
- **Input carries over between trials.** This was already in the sim: cycle 0 uses the previous trial's input, and same-A items also share the A from the previous trial. In the Checkpoint 0 check (CA3, seed 1, 4 conditions, 3 readouts), this changed same-A − baseline by at most 0.014. That check didn't cover the other layers or all 11 conditions. `ab_0` also follows a different trial than in the sim's own test.
- **There is only one item set and one set of connections.** Every run uses the same items and the same random connections, which are built once from a fixed seed. The CIs therefore reflect different starting weights and training order, not different items or connections.
- **There are many comparisons,** and the CIs aren't corrected. At n = 100, even very small differences can exclude 0.
- **Study patterns were logged but not analysed.** That's still open decision 3 in the plan. They were recorded in test mode, so they aren't the same as activity during training.

## Files

- `rsa_summary.csv`: the mean and CI for every condition, layer, readout, checkpoint and measure. It has the plan's columns plus `similarity` and `n`. The End − Switch change is listed as the checkpoint `end-switch`.
- `rsa_paired.csv`: paired differences vs C1, XCal vs matched snapshot, and C5 − C4, with a `ci_excludes_0` column.
- `rsa_vs_behaviour.csv`: End separation correlated with AB and AC recall, for every layer and readout.
- `rsa_separation.svg`, `rsa_layers.svg`, `rsa_readout.svg`, `rsa_vs_retention.svg`: the figures above.
- `pilot/`: results from the 10-run pilot. Those 10 runs are also part of the 100.
- **Outside the repo, in `C:/Users/drake/rsa_patterns/`:** the raw patterns (3,300 `.npz` files, about 3.5 GB), per-run measures (`rsa_runs.csv`), behaviour (`rsa_behaviour.csv`), and the analysis scripts and test harness (`scripts/`). This folder isn't backed up.
