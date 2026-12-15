# CLPS1492-Final-Project

11/20/2026 - Drakeson Hu
Focus is on proper implementation and initial testing of the continuous waveforms for the DG and CA3 paths.
 - the CA1 inputs and the DG-CA3 paths now have a working implementation of continuous projection scaling
     - both paths are both determined by a cosine function, with peaks and troughs aligned to the original on/off phases as the original network
     - the cosine function is wrapped in a hyperbolic tangent (tanh) function. The n parameter varies how smooth the function is with the parameter k. At k = 0, the function is equivalent to the pure cosine function. Increasing k gives a sequence of functions converging pointwise to the original discrete version, so as k increases, we approximate the discrete, original code.
 - using the tanh wrapper function, we vary the "smoothness" of the wave. Using this parameter, we varied the two pathways' smoothness separately, with 5 values for each pathway, and one additional control condition for the original discrete code vs our approximately discrete version. Thus, we get 6 conditions per pathway. We tested all combinations, giving us a 36-condition sweep.
    - each condition was tested with 100 runs, using a deterministic seed based on trial index. We measured time to convergence and AB recall accuracy on the AB/AC paired task. Results can be found in ch7/hip/results/n100
 - all code was written with Claude Opus 5.5, with details in AI_LOG.md

11/21/2026 - Drakeson Hu
Xcal implementation into network. Changed the learning rule from snapshot-based plus-minus phase error calculation to xcal. 
 - We swept Mtau values for xcal and found that optimal Mtau values massively reduce the performance difference between the discrete and continuous theta models.
 - results can be found in ch7/hip/results/xcal

11/26/2026 - Lorine 
- Added theta noise to the CA1 gate (ECin → CA1 and CA3 → CA1). On each AC training trial, the gate is shifted randomly by up to ±ThetaJitterCA1 steps of the 100-step cycle. The DG gate and learning snapshots stay fixed, and AB training and testing - no noise is out.
- Sweep  noise levels 0, 10, 25, and 50, 10 runs then 100 runs each, for the continuous and discrete models. Measured AB retention, AC learning, 

12/13/2026 - Drakeson Hu
Merged Lorine's theta jitter (hip.noise.go) into ch7/hip/hip.go, unchanged except:
 - no random number is drawn when ThetaJitterCA1 = 0, so jitter-0 runs reproduce the earlier hip.go results exactly
 - pattern logging (LogPatterns) probes with the shift set to 0, so a leftover AC-trial shift doesn't leak into the probes
 - **Note on discrete theta:** thetaEC returns the original on/off switch whenever ThetaKCA1 < 0 and ignores the phase shift, so ThetaJitterCA1 has no effect under discrete theta. Jitter only acts with ThetaKCA1 >= 0 (cosine or tanh-sharpened cosine). Discrete-theta jitter results from this code equal the no-jitter results; any discrete jitter effect must come from a different implementation. (Branden's root hip.go has a separate fixed phase offset, ThetaPhaseCA1 / ThetaPhaseDG, which does shift the discrete gate, but it is not per-trial jitter and is not part of this merge.)

12/15/2026 - Drakeson Hu
Jitter on a near-discrete gate, robustness figures, and cleanup.
 - ThetaKCA1 = ThetaKDG = 1000 gives a near-step tanh gate that matches discrete theta at jitter 0 (AB retained 0.625 vs 0.634, epochs to learn AB 2.81 vs 2.83, n = 100) and, unlike k < 0, is shifted by ThetaJitterCA1. With it, the merged code reproduces Lorine's discrete jitter results: AB retained 0.63 -> 0.24 and AC learned 1.00 -> 0.84 from jitter 0 to 50. Continuous theta (k = 0) is less robust: AB 0.50 -> 0.29, AC 1.00 -> 0.63, and 95 of 100 runs fail to learn AC at jitter 50 (63 of 100 for near-discrete). Logs, harness and summary in ch7/hip/results/jitter.
 - Timing-robustness figures in ch7/hip/results/xcal: sensitivity_profile (slope of AB retention between neighbouring timings, per rule), theta_effect_2part (discrete - continuous per timing, and its mean over timings before cycle 75: XCal 0.046 vs snapshot 0.079, paired difference -0.032 [-0.049, -0.009]), snap_vs_avgm_split_noshade and sweep_xcal_vs_snap. Schematic of both learning rules in ch7/hip/results/schematics/fig_error_implementations.
 - Branden's root hip.go replaced by theta_phase_offset.go: an excerpt (not built) of his fixed theta phase offsets, ThetaPhaseCA1/ThetaPhaseDG, the only part not already in ch7/hip/hip.go, with notes on porting it. The full file is in git history.
 - Removed draft figures and the merge planning notes (merge_noise_plan.md, noise_implementation.md); their content is summarized in AI_LOG.md section 6.
