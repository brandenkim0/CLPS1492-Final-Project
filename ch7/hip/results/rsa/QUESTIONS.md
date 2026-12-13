# RSA: questions and decisions

All checkpoints are done. The full results (100 runs per condition) are in `REPORT_rsa.md`. They use the defaults below, except where a decision is recorded. The numbers in the next section are from the 10-run pilot.

## New at Checkpoint 1: the direction of change depends on the readout
In CA3 (Pearson), all four XCal conditions change in opposite directions at cycles 25 and 75. The table shows the End - Switch change in separation (mean of 10 runs). All eight 95% CIs exclude 0 (uncorrected).

| Condition | Cycle 25 | Cycle 75 |
|---|---|---|
| XCal MTau 60, discrete | +0.060 | -0.087 |
| XCal MTau 60, both cosine | +0.072 | -0.096 |
| XCal MTau 40, discrete | +0.040 | -0.073 |
| XCal MTau 40, both cosine | +0.054 | -0.068 |

Same-A similarity moves the same way: it rises at cycle 25 and falls at cycle 75, staying above baseline at both. In the H1/H2 table, cycle 25 counts as H1, while cycle 75 isn't covered (point 4). The readout choice therefore affects which row a condition falls in, so it's worth deciding before seeing all 100 runs. *Default for the headline figures: mean25-74, as the plan proposes. `rsa_readout.svg` shows every readout.*

## Decided (November 30)
- **Conditions:** the 11 below, with matched snapshot cycles **38 and 58**.
- **Extra comparisons:** each XCal condition vs its matched snapshot, with the same seeds and theta (XCal 60 vs 38, XCal 40 vs 58), as well as vs C1.
- **Raw patterns:** `C:/Users/drake/rsa_patterns/<condition>/seedNNN_<checkpoint>.npz`, outside OneDrive and git. Summaries and figures stay in `results/rsa/`.

Points 1 and 2 below are the original questions, kept for reference.

### 1. Which conditions, and what does "matched" mean?
I read "MTau 40 and 60 matched" as XCal at MTau 40 and 60, plus the snapshot rule at the matching cycles (ActQ1 = ActM), with both discrete and both-cosine theta. With C1–C3 from the plan, that makes 11 conditions. These are the ones I checked:

| Condition | Discrete: AB retained | Both cosine: AB retained |
|---|---|---|
| Original snapshot (25, 75): C1, C2 | 0.634 | 0.502 |
| Snapshot (25, 25): C3 | 0.726 | not included |
| XCal MTau 60: C4, C5 | 0.720 | 0.696 |
| Snapshot (38, 38), matched to MTau 60 | 0.668 | 0.495 |
| XCal MTau 40 | 0.726 | 0.657 |
| Snapshot (58, 58), matched to MTau 40 | 0.599 | 0.577 |

- **Exact cycles:** the snapshot grid used 38 and 58 (98 − MTau). The exact mean-lag matches are **39 and 59** (99 − MTau). 38 and 58 have earlier results to check against, but 39 and 59 don't. *Default: 38 and 58.*
- **Matched on timing, not retention:** the timing-matched pairs don't retain AB equally well.
- **Comparisons:** section 6 only compares each condition with C1. Should I also compare each XCal condition directly with its matched snapshot? *Default: no, only what the plan lists.*

### 2. Where should the raw patterns go?
They take about 1.1 MB per file, 3.3 MB per run and **3.65 GB for 11 conditions × 100 runs** (compressed `.npz`, study patterns included). `results/rsa/` is inside both OneDrive and the git repo, so OneDrive would probably sync them, and they could be committed by accident. *Default: `results/rsa/`, as the plan says. I won't start the pilot until you confirm this.*

## Design points (each has a default)

### 3. The separation score runs backwards
Separation = same-A − baseline, so a **higher** score means AB and AC are **less** separated. *Default: keep the formula and name, and say this on every figure.*

### 4. The H1/H2 table leaves out some outcomes
- **Missing cases:** there's no row for same-A similarity that falls after Switch but stays above baseline, or that rises but stays below baseline. The first case came up in the seed 1 check, so it can happen.
- **Cues already overlap:** the input cues correlate 0.334 for the same A and 0.010 for different As. Falling below baseline therefore means overcoming that overlap. In the seed 1 check, CA3 same-A was already above baseline at Init, before any training.
- **AC is untrained at Switch:** at that point, the AC cue is a familiar A in a new context, and it may call up the AB pattern. A drop from Switch to End could come from AC being learned, without any active repulsion. These measures alone can't tell the two apart.

*Default: keep the table and report the missing cases as "not covered by the table".*

### 5. The previous trial's input leaks into the first cycle
This was already in the sim. At the start of a trial, the Input layer is clamped before the new item is loaded, so cycle 0 sends the **previous** trial's input. AB_i and AC_i always follow items with the same A (A_(i−1)), so the leak could raise same-A similarity.

I compared patterns with and without the leak (CA3, seed 1, 4 conditions, 3 checkpoints, readouts 25, 75 and mean 25–74, leaving out item 0):
- It changed same-A − baseline by **at most 0.014** (Init, cycle 75, both cosine), and by at most 0.010 at Switch and End.
- Individual patterns changed more. At Init, cycle 75, both cosine, the mean correlation between the two versions was 0.87 (this figure includes item 0).

Item 0 is different: before `ab_0`, the sim's own test has the last training trial, but at Switch and End the probe has `lure_9`. One ECout unit for `ab_0` differed by up to 0.98. The other 19 items matched the sim's own test exactly.

*Default: keep the leak, so the probe matches the standard test.*

### 6. Study patterns are possible and already logged
The full pair is presented at the Input layer, which feeds ECin one-to-one. It runs in **test mode**: ECout isn't clamped, and DG→CA3 has its weaker test strength (1, not 4 as in training). These are not the patterns the network has during actual training trials. *Default: log them this way. Whether to analyse them is open decision 3 in the plan.*

### 7. Some runs switched to AC at the cutoff
In these runs, Switch doesn't reliably mean "AB has been learned". Runs with `firstPerfect = 10`, out of 100:

| Condition | Discrete | Both cosine |
|---|---|---|
| Original snapshot (25, 75) | 0 | 18 |
| Snapshot (25, 25) | 2 | not included |
| Snapshot (38, 38) | 12 | 38 |
| Snapshot (58, 58) | 18 | 17 |
| XCal MTau 40 and 60 | 0 | 0 |

A run that first got AB perfect at exactly epoch 10 is counted here too. *Default: keep all runs and report these counts.*

## Readouts as logged
- **25, 50, 75 and 99:** activity after that many cycles. 75 is the sim's recall readout. 99 is one cycle before the trial ends.
- **mean25-74:** the mean over cycles 25–74, counting from 0. These are the 50 cycles when CA3 drives CA1 in the discrete schedule.
- **Constant patterns:** correlation is undefined if every unit has the same activity. None of the DG, CA3 or CA1 test-cue patterns did in the seed 1 check (4 conditions, 3 checkpoints, all 5 readouts). If one turns up later, I'll leave that pair out and report how many there were.
