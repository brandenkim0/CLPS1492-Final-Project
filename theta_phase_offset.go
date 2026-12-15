//go:build ignore

// Fixed theta phase offsets (Branden Kim). NOT BUILT: excerpt kept for reference.
//
// What it does: delays the CA1 gate (ECin->CA1 and CA3->CA1) by ThetaPhaseCA1
// cycles and the DG->CA3 gate by ThetaPhaseDG cycles, the same on every trial.
// Unlike Lorine's per-trial jitter (ThetaJitterCA1 in ch7/hip/hip.go), the
// offset also shifts the discrete gate (ThetaK* < 0), wrapping around the
// 100-cycle trial, and it can move the DG gate.
//
// Status: written against an older copy of ch7/hip/hip.go (full file in git
// history, commit d6e8eaa, as /hip.go). ch7/hip/hip.go is the model; it has no
// phase offsets. Only the code that differs from it is kept below.
//
// To port into ch7/hip/hip.go:
//  1. Add the two Config fields below.
//  2. Give thetaEC's discrete branch the wrapped shift below, and thetaDG a
//     phase argument with the moving hold point.
//  3. In ConfigLoopsHipContinuous's thetaUpdate, pass
//     ThetaPhaseCA1 (+ thetaCA1Shift) to thetaEC and ThetaPhaseDG to thetaDG.
//  Caution: if the jitter shift reaches the discrete branch, jitter starts to
//  affect discrete theta, which changes documented behaviour (README 12/13).
//  Check that offset 0 reproduces current results exactly.

package main

import "cogentcore.org/core/math32"

// Config fields (add to Config in ch7/hip/hip.go):
//
//	// ThetaPhaseCA1 delays the ECin/CA3 -> CA1 gate by this many cycles (0 = original timing).
//	ThetaPhaseCA1 float32 `default:"0"`
//
//	// ThetaPhaseDG delays the DG -> CA3 gate by this many cycles (negative = earlier, 0 = original timing).
//	ThetaPhaseDG float32 `default:"0"`

// thetaEC is the EC-side CA1 gate in [0,1], delayed by phase cycles.
// k < 0: discrete switch (EC on for cycles 0-24 and 75-99), shifted with wraparound.
// k >= 0: cosine, tanh-sharpened for k > 0.
func thetaEC(cycle int, k, phase float32) float32 {
	if k < 0 {
		c := ((cycle-int(phase))%100 + 100) % 100
		if c < 25 || c >= 75 {
			return 1
		}
		return 0
	}
	x := math32.Cos(2 * math32.Pi * (float32(cycle) - phase) / 100)
	if k > 0 {
		x = math32.Tanh(k*x) / math32.Tanh(k)
	}
	return 0.5 * (1 + x)
}

// thetaDG is the DG -> CA3 gate in [0,1]: the rising edge of the theta gate,
// held on from cycle 50 + phase (the hold point moves with the delay, so there
// is no step where the two parts join).
func thetaDG(cycle int, k, phase float32) float32 {
	if cycle >= 50+int(phase) {
		return 1
	}
	return 1 - thetaEC(cycle, k, phase)
}

// In thetaUpdate (ConfigLoopsHipContinuous), the gates were computed as:
//
//	ec := thetaEC(ctx.Cycle, ss.Config.ThetaKCA1, ss.Config.ThetaPhaseCA1)
//	dg := thetaDG(ctx.Cycle, ss.Config.ThetaKDG, ss.Config.ThetaPhaseDG) * dgMax
