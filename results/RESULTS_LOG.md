# 🧪 Results log

One section per figure. Write it when the figure is done (part of "definition of done" in PLAN.md).
This file becomes the "what we learned / limitations" slide.

## Fig. 4D: jump vs flow phase diagrams (Luiz) ✅ draft
**What we did.** Python port of the authors' local and global models (N = 64, RK4, dt = 0.005 τ). For 4 shift distances, swept 24 input widths × 28 input amplitudes and classified the outcome like the authors' code.
**Matches the paper.**
- Local model: the jump threshold for a narrow input is constant across shift distances (1.37 normalized strength at 60/90/120/150°). The paper's red dashed line is flat at ≈1.35.
- Global model: the threshold increases with shift distance (2.5 → 4.5 → 6.9 → 8.8) and the y-range needed is ~10× larger, as in the paper.
- Broad inputs produce flows; narrow strong inputs produce jumps; flow region shrinks with distance.
**Differences / why.** Coarser grid → staircase edges. TODO (Luiz): compare region shapes in detail.

## Fig. 1: tracking & darkness (Julia)
**What we did.**
**Matches the paper.**
**Differences / why.**

## Fig. 2: competition (Elizabeth) ✅ draft
**What we did.** Settled a bump at 0, then applied a narrow input (width 0.2, "laser") at a chosen angle for 5 tau (t = 2..7), simulated 30 tau (N = 64, RK4). Local model with amp = 3 x bump peak; global model with amp = 10 x bump peak. Fig. 2F: old-bump activity at the end of the laser / before, for laser distances 22.5-180 deg. `python scripts/fig2_competition.py`
**Matches the paper.**
- Local model: the new bump takes over and the old bump is silenced (old-bump neuron falls to ~0 within ~5 tau). After the laser is off the new bump stays at the stimulated site: one bump at 180 deg, no old bump (Fig. 2C/D).
- Old-bump suppression is near-complete at all distances tested (Fig. 2F). Only the closest laser (22.5 deg) leaves ~19% of the old activity, because the bump flows smoothly to the laser (0 -> 14 -> 19 -> 21 -> 22 deg) instead of being replaced.
- Global model needs far stronger input: on our amplitude grid (1, 2, 3, 4, 6, 8, 10, 12) the new bump is adopted from 2x (local) vs 10x (global), so the thresholds are bracketed as 1-2x vs 8-10x, i.e. roughly 4-10x more laser for the global model, consistent with the Fig. 4 result that the global model needs ~10x larger inputs.
**Differences / why.** The suppression curve is nearly flat, while the paper's data are noisier and show graded suppression. Our model is deterministic and the laser is strong; we did not sweep laser amplitude in 2F. Local-model thresholds are for width 0.2 only.

## Fig. 3: drift (Elizabeth) ✅ draft (WTA part is a null result)
**What we did.** Local model, N = 64: bump settled at 180 deg, 30 noisy trials (noise 0.04 x bump peak, T = 600 tau, seed 42), PVA position sampled every 5 tau. Same for WTA with noise scanned 0.005-0.028. `python scripts/fig3_drift.py`; step-by-step walkthrough in `notebooks/02_reproduce_fig2_fig3.ipynb`
**Matches the paper.**
- Local: the bump survives in 30/30 trials and drifts gradually: net drift over 600 tau has median 8 deg, max 34 deg; per-5-tau steps have median 1.4 deg, max 7.6 deg, with no jumps (Fig. 3B/D).
- Noise of 0.10 x peak kills the bump in 30/30 trials (network falls into its near-silent state).
**Differences / why.**
- WTA does NOT reproduce the paper's jumping (fig. S3E). We scanned alpha in {0.5, 0.8, 0.9, 0.95}, beta*u*/b in {1.05, 1.3, 2.0} and noise 0.01-0.2 x u* (10 trials, 300 tau each). Result: at low noise the winner never moves; at ~0.03 x u* it collapses to a near-silent state (rectified noise on the 63 silent neurons inhibits it); at 0.1 x u* activity is diffuse. In no setting did a dominant winner hop to another neuron. So WTA vs local is "frozen winner / collapse" vs "gradual drift", not "jump vs gradual". The paper gives no WTA parameters (our choice) or noise model, so other choices may jump; we did not explore other connectivity variants. Present as a limitation.
- Noise is a stand-in for biological variability (synaptic noise, unmodelled inputs); noise units are arbitrary.

## Fig. 4G: jump threshold 90° vs 180° (Luiz)
**What we did.**
**Matches the paper.**
**Differences / why.**
