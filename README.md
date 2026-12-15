# Discrete to Continuous: Adjusting the Leabra Hippocampal Theta Model

**Branden Kim, Drakeson Hu, Lorine Makokha**<br>
Brown University | Computational Cognitive Neuroscience | Fall 2026

## Overview

How precisely must the hippocampus separate memory encoding and retrieval to prevent interference?

This project extends the [Leabra hippocampal model](https://github.com/CompCogNeuro/sims) to investigate how the shape and timing of theta oscillations influence learning and memory. The original model uses discrete switches to alternate between encoding and retrieval. Biological theta oscillations, however, exhibit gradual transitions and temporal variability.

We investigate three modifications to the original model.

| Experiment | Research question |
|---|---|
| **Continuous scaling** | How sharply must encoding and retrieval be separated? |
| **Theta jitter** | How reliably must these processes occur at particular times? |
| **Error-based learning** | Does the learning rule determine the network's sensitivity to temporal imprecision? |

## Background

We evaluate the model using the **AB/AC paired-associates task**, a standard paradigm for studying memory interference.

1. **AB training** — The network learns to associate cues (A) with responses (B).
2. **AC training** — The network learns new responses (C) to the same cues (A).
3. **Testing** — The network is evaluated on its ability to recall both sets of associations.

The challenge is to learn new associations without overwriting previously acquired memories.

Our primary performance measures are **AB retention** after AC training and **learning speed**, measured by the number of epochs required to learn AB. We also evaluate AC recall and responses to unfamiliar stimuli (lures).

For a detailed walkthrough of the original hippocampal architecture and task, see the [model documentation](ch7/hip/README.md).

## Experiments

### 1. Continuous scaling

We replace the original discrete projection switches with continuous functions that regulate information flow along two sets of pathways.

- **EC → CA1 and CA3 → CA1** regulate the balance between encoding and retrieval.
- **DG → CA3** regulates input from the dentate gyrus to CA3.

We parameterize the sharpness of these transitions using a hyperbolic tangent applied to a cosine wave. The parameter $k$ determines how closely the waveform approximates the original discrete switch.

| Parameter | Waveform |
|---|---|
| $k < 0$ | Original discrete switch |
| $k = 0$ | Pure cosine |
| $k > 0$ | Increasingly sharp transitions as $k$ increases |

We independently vary the sharpness of both pathways across six settings each, producing **36 conditions with 100 runs per condition**.

[Results and heatmaps](ch7/hip/results/n100/)

### 2. Theta jitter

We introduce temporal variability by randomly shifting the CA1 gate on each AC training trial. The DG gate, learning snapshots, AB training, and testing remain unchanged.

We compare continuous and near-discrete waveforms across jitter levels ranging from 0 to ±50 cycles within a 100-cycle trial.

Because the original discrete switch ignores phase shifts, we use $k = 1000$ to approximate discrete theta in the jitter experiments.

[Results and simulation logs](ch7/hip/results/jitter/)

### 3. Error-based learning

The original hippocampal model calculates learning errors using snapshots of neural activity taken at specific points in the theta cycle. This may make learning particularly sensitive to the timing of encoding and retrieval.

We compare two learning rules.

- **Snapshot learning** compares neural activity sampled at specific moments.
- **XCal learning** compares running averages of neural activity over different timescales.

We vary the snapshot timing and XCal averaging time constant ($M_\tau$) to investigate how each learning rule responds to changes in theta dynamics.

![Comparison of snapshot and XCal learning](ch7/hip/results/schematics/fig_error_implementations.png)

[Snapshot results](ch7/hip/results/snapcyc/) · [XCal results](ch7/hip/results/xcal/)

## Key findings

**Continuous theta impairs performance under the original learning rule, but much of this impairment disappears with appropriately tuned XCal learning.**

| Theta waveform | Learning rule | AB retention ↑ | Epochs to learn AB ↓ |
|---|---|---:|---:|
| Discrete | Snapshot | 63.4% | 2.83 |
| Continuous | Snapshot | 50.2% | 5.33 |
| Discrete | XCal ($M_\tau = 73$) | 70.7% | 2.50 |
| Continuous | XCal ($M_\tau = 73$) | 68.6% | 2.64 |

*Means across 100 runs per condition. Continuous theta uses cosine scaling on both pathways. All four conditions use zero jitter.*

Three main findings emerge.

- **Waveform matters.** Replacing discrete switches with continuous oscillations reduces AB retention and slows learning under the original snapshot rule.
- **Timing matters.** Large amounts of theta jitter impair both memory retention and the acquisition of new associations.
- **The learning rule matters.** With an appropriately tuned averaging time constant, XCal substantially reduces the performance difference between discrete and continuous theta.

These findings suggest that the network's sensitivity to temporal precision depends partly on how it computes learning errors.

![Comparison of theta effects across learning rules](ch7/hip/results/xcal/theta_effect_2part.png)

## Running the model

### Requirements

- Go 1.23.4 or later
- A graphical desktop environment

The repository includes the Go module and dependency definitions.

### Launch the simulation

From the repository root, run

```bash
cd ch7/hip
go run .
```

The simulation opens an interactive GUI. Select **Init**, then **Run** in training mode to begin an experiment.

### Configuration

The main experimental parameters are defined in [`hip.go`](ch7/hip/hip.go) and can be configured through `ch7/hip/config.toml`.

| Parameter | Default | Description |
|---|---:|---|
| `ThetaKCA1` | `-1` | Sharpness of the CA1 input gates |
| `ThetaKDG` | `-1` | Sharpness of the DG → CA3 gate |
| `ThetaJitterCA1` | `0` | Maximum random CA1 phase shift in cycles |
| `XCal` | `false` | Enables XCal learning |
| `XCalMTau` | `10` | Medium-term averaging time constant |
| `MinusCycleQ1` | `25` | Timing of the first learning snapshot |
| `MinusCycleM` | `75` | Timing of the second learning snapshot |
| `NRuns` | `10` | Number of independent simulation runs |
| `NEpochs` | `20` | Maximum training epochs per run |

For example, create a `config.toml` file with the following settings to run continuous theta with tuned XCal learning.

```toml
ThetaKCA1 = 0
ThetaKDG = 0
ThetaJitterCA1 = 0

XCal = true
XCalMTau = 73

NRuns = 100
```

Restart the simulation after changing the learning rule so that the network is rebuilt with the appropriate learning pathways.

## Repository structure

```text
.
├── ch7/
│   ├── hip/
│   │   ├── hip.go                # Main hippocampal model
│   │   ├── README.md             # Original model walkthrough
│   │   ├── *.tsv                 # Training and testing patterns
│   │   └── results/
│   │       ├── n100/             # Continuous scaling experiments
│   │       ├── jitter/           # Theta jitter experiments
│   │       ├── snapcyc/          # Snapshot timing sweeps
│   │       ├── xcal/             # XCal sweeps and rule comparisons
│   │       ├── rsa/              # Representational similarity analysis
│   │       └── schematics/       # Learning rule illustrations
│   ├── abac/                     # Original cortical AB/AC model
│   └── priming/                  # Original priming simulation
├── theta_phase_offset.go         # Reference code for fixed phase offsets
├── AI_LOG.md                     # Development history and AI disclosure
├── go.mod
└── go.sum
```

The primary implementation is [`ch7/hip/hip.go`](ch7/hip/hip.go). The other Chapter 7 simulations are retained from the original repository. `theta_phase_offset.go` is an archived experimental extension excluded from the active build.

## Data and reproducibility

The [`results`](ch7/hip/results/) directory contains simulation outputs, summary statistics, figures, and analysis scripts. The main parameter sweeps use 100 runs per condition with matched random seeds to support paired comparisons.

| Analysis | Data | Visualization |
|---|---|---|
| Continuous scaling | [Summary](ch7/hip/results/n100/grid_summary.csv) | [Heatmaps](ch7/hip/results/n100/grid_heatmaps.svg) |
| Theta jitter | [Summary](ch7/hip/results/jitter/summary.txt) | [Run logs](ch7/hip/results/jitter/) |
| Snapshot timing | [Summary](ch7/hip/results/snapcyc/snap_summary.csv) | [Timing sweep](ch7/hip/results/snapcyc/snap_sweep.svg) |
| XCal averaging | [Summary](ch7/hip/results/xcal/mtau/mtau_summary.csv) | [Averaging sweep](ch7/hip/results/xcal/mtau/mtau_sweep.svg) |
| Learning rule comparison | [Analysis script](ch7/hip/results/xcal/theta_effect_2part.py) | [Comparison](ch7/hip/results/xcal/theta_effect_2part.png) |
| Representational similarity | [Report](ch7/hip/results/rsa/REPORT_rsa.md) | [Layer comparisons](ch7/hip/results/rsa/rsa_layers.svg) |

Individual experimental conditions can be run through the simulation. The repository preserves the results of the full parameter sweeps, although some original batch execution scripts are no longer included.

## Authors and contributions

- **Branden Kim** — Continuous projection scaling
- **Lorine Makokha** — Theta jitter and temporal variability
- **Drakeson Hu** — Error-based learning and temporal sensitivity

## Acknowledgments

This project builds on the [Computational Cognitive Neuroscience simulations](https://github.com/CompCogNeuro/sims) and the [Leabra framework](https://github.com/emer/leabra).

AI tools assisted with implementation, parameter sweeps, data analysis, and figure generation. See [AI_LOG.md](AI_LOG.md) for details.

This README was written by GPT-6.3 Astra using a draft of the accompanying paper and an examination of the repository as context.
