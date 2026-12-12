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

## Fig. 1: tracking & darkness (Julia) 🟨 draft, review pending
Run: `python scripts/fig1_tracking_and_darkness.py` (~10 s) → `figures/fig1_tracking_and_darkness.png`, `figures/fig1IJK_summary.png`, `figures/fig1_darkness_drift.png`.

**What we did.** Local model, N = 64. A simulated fly turns randomly (random-walk heading). For 60 τ the lights are on: the bar is a weak, broad input bump (1× the bump's peak) at the heading position. Then 60 τ of darkness: input = 0, but the fly keeps turning. Small noise (0.04 × bump peak) is on the whole time. Bumps and width are measured on 16 "ROIs" (4 neurons each), like the imaging. We repeated this for 10 simulated flies (Fig. 1I–K), and ran 20 extra 200 τ trials in darkness for the drift (step 5).

**Results (10 flies, mean ± SD).**
| | lights on | darkness | paper (Fig. 1I–K, read off the plot, approx.) |
|---|---|---|---|
| number of bumps | 1.02 ± 0.03 | 1.00 ± 0.00 | ≈ 1.05–1.15 |
| bump width | 70 ± 4° | 69 ± 0° | ≈ 90° (full width at half max) |
| correlation PVA vs heading | 0.74 ± 0.18 | 0.06 ± 0.55 | ≈ 0.5–0.6 with a visual scene, ≈ 0 in darkness |

- Lights on: the bump follows the heading, about **4.5 τ late** (typical error 28°).
- Darkness: the bump **stays** and no longer follows the turns (correlation ≈ 0). With noise it **drifts slowly**: typically 6° after 50 τ, 11° after 200 τ. Its height stays constant and there is always exactly one bump (1.002 bumps per frame, never 0).

**Matches the paper.** One bump; it tracks the visual cue; it persists in darkness without being updated by turns (paper Fig. 1H, 1K: correlation ≈ 0 in darkness); slow drift in darkness.

**Differences / why.**
- *Correlation with the cue is higher in the model (0.74 vs ≈ 0.55).* Our model has no other inputs, no measurement noise and no calcium-indicator delay. The real fly sees a complex scene, and the bump–scene offset varies between flies (Fig. 1L).
- *Width 70° vs ≈ 90°.* Different measures: the paper uses the full width at half maximum of the calcium signal (GCaMP blurs and slows activity). We count the neurons above 10 % of the peak (our half-max width is only ≈ 40°). The bump width in the model is set by the connection parameters (α, β, D), which the authors chose for a ≈ 90° bump at N = 256.
- *Darkness correlations scatter widely (−0.9 to 0.8).* Two independent random walks can look correlated by chance over 60 τ. The average is ≈ 0, as in the paper, which shows similar scatter.
- *Time is in τ, not seconds.*

**Answers to the slide questions.**
- *Why does the bump lag behind the cue? What sets the lag?* The bump can only move by "flowing": the cue excites the neurons on one side of the bump, and the network takes time (several τ) to rebuild the bump there. A stronger cue pulls harder, so the lag is shorter: 9.9 τ at 0.5×, 5.3 τ at 1×, 3.1 τ at 2× the bump peak (no noise). The lag is set by the time constant τ and by how strong the cue is compared with the network's own recurrent input.
- *What would a network with W = 0 do in darkness?* Not simulated yet (PLAN step 6, bonus). Prediction: without recurrent connections there is nothing to hold the bump up, so in darkness it decays within a few τ to the flat background. No persistence → not a ring attractor.

## Fig. 2: competition (Elizabeth)
**What we did.**
**Matches the paper.**
**Differences / why.**

## Fig. 3: drift (Elizabeth)
**What we did.**
**Matches the paper.**
**Differences / why.**

## Fig. 4G: jump threshold 90° vs 180° (Luiz)
**What we did.**
**Matches the paper.**
**Differences / why.**
