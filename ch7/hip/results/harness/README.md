# Run harness

`sweep_test.go.txt` runs the model headless (no GUI) for many seeds and writes one CSV row per run. It produced the run data in `results/`. It is stored as `.txt` so `go test ./...` does not start hours of sweeps.

## Use

From the repo root, in PowerShell:

```powershell
Copy-Item ch7/hip/results/harness/sweep_test.go.txt ch7/hip/sweep_test.go
cd ch7/hip
$env:HIP_SET = "theta"; $env:HIP_RUNS = "100"; $env:HIP_OUT = "theta_runs.csv"
go test -run 'TestSweep$' -timeout 0
```

Delete `ch7/hip/sweep_test.go` when done. Each run takes about 5 s on one core.

| Variable | Meaning |
|---|---|
| `HIP_SET` | Condition set (table below). |
| `HIP_RUNS` | Runs per condition. Run r uses seed r + 1, so runs are paired across conditions. |
| `HIP_OUT` | Output CSV (relative to `ch7/hip`). |
| `HIP_CONDS` | Optional comma list of condition names, to run only some. Useful for running conditions in parallel, one process each. |
| `HIP_RUN0` | Optional first run index, to split runs across processes. |
| `HIP_SNAP` | For `snapcyc`: `grid` crosses every ActQ1 cycle with every ActM cycle. |
| `HIP_JITTER` | Optional comma list of `ThetaJitterCA1` values; each condition is run at each. |
| `HIP_PATTERNS` | Optional directory: save layer patterns per run (for RSA). |

The output has the columns `cond, kCA1, kDG, xcal, mtau, minusQ1, minusM, run, lastEpoch, firstPerfect, TstABMem, TstACMem, TstLureMem, wthash, jitter`. `lastEpoch` and `firstPerfect` count from 0 (`firstPerfect = 10` means AB was never learned). `wthash` is a hash of the final weights, for checking that two runs are identical.

## Which set made which data

| Data file | Command settings |
|---|---|
| `theta_n100/abmem_all_runs.csv` (Branden's runs, paper Fig. 9) | `HIP_SET=theta HIP_RUNS=100` reproduces all 700 runs exactly (conditions are named `both_k<k>` instead of `disc`, `cos`, `k1`, ...) |
| `n100/sweep_runs.csv` | `HIP_SET=sweep HIP_RUNS=100` |
| `sweep_runs.csv` (10-run pilot) | `HIP_SET=sweep HIP_RUNS=10` (the pilot had no k = 0 conditions) |
| `n100/grid_runs.csv` | `HIP_SET=grid HIP_RUNS=100` |
| `xcal/xcal_runs.csv` | `HIP_SET=xcal HIP_RUNS=100` |
| `xcal/mtau/mtau_runs.csv` | `HIP_SET=mtau HIP_RUNS=100` |
| `snapcyc/snap_runs.csv` | `HIP_SET=snapcyc HIP_SNAP=grid HIP_RUNS=100`, plus `HIP_SET=early HIP_CONDS=q0_m0_disc,q0_m0_both,q5_m5_disc,q5_m5_both,q15_m15_disc,q15_m15_both HIP_RUNS=100` |
| `rsa/` | `HIP_SET=rsa HIP_RUNS=100 HIP_PATTERNS=<dir>` (the RSA analysis scripts are not in the repo) |
| `jitter/` | Separate harness: `jitter/jit_test.go.txt` (see `jitter/summary.txt`) |

The stored `mtau_runs.csv` and `snap_runs.csv` also have a `theta` column (`disc`, `cos`, `dg` or `both`, the suffix of `cond`), which the figure scripts use, and no `wthash` or `jitter` columns. Add that column if you regenerate them.

## Traces for Fig. 15 (`schematics/fig_error_implementations`)

```powershell
$env:HIP_ACTTRACE = "traces"; go test -run 'TestActTrace$'    # traces/both_disc.csv, both_cos.csv: every CA1 unit, snapshot rule
$env:HIP_XTRACE = "xtrace.csv"; go test -run 'TestXcalTrace$' # CA1 unit 364 under XCal, MTau 75
python results/schematics/schematics_combined.py <out dir> traces/both_disc.csv 364 xtrace.csv
```

(Create the `traces` folder first.)

Checked on 2026-12-15: rerunning sets `sweep`, `grid`, `xcal`, `mtau`, `snapcyc` and `early` reproduces the stored per-run results exactly.
