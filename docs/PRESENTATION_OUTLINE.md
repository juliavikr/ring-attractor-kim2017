# 🎤 Presentation outline: 20 minutes, 15 December

Rule of thumb: **1 slide ≈ 1 minute**. Target **18 min** of talking, so we have a 2-min buffer.
Each person presents ≈ 6 min. Handovers are one sentence ("…and Luiz will now show how we model this").

| # | Slide | Content | Speaker | Time | Figure source |
|---|---|---|---|---|---|
| 1 | Title | paper, our names | Julia | 0:20 | — |
| 2 | The problem | How do you know which way you're facing in the dark? A heading signal must be **unique**, **persistent**, **updatable** | Julia | 1:00 | drawing |
| 3 | Ring attractor idea | neurons on a ring, bump = heading; theory since 1995 | Julia | 1:30 | our tutorial §3 plot |
| 4 | The fly + the tools | central complex, EB, E-PG; 2-photon imaging (GCaMP) **and** optogenetics (CsChrimson) | Julia | 1:30 | paper Fig. 1A–D, 2A (cite) |
| 5 | Fig. 1: result + ours | bump tracks the scene, persists in darkness; our simulation next to theirs | Julia | 1:30 | paper 1G/H + `fig1_tracking_and_darkness.png` |
| 6 | The model | equation term by term; local vs global vs WTA connectivity | Luiz | 1:30 | tutorial §2 plot |
| 7 | Jump vs flow | what they are; our example | Luiz | 1:15 | `fig4AB_flow_and_jump_examples.png` |
| 8 | Phase diagrams | paper Fig. 4D vs ours, side by side | Luiz | 2:00 | paper 4D + `fig4D_phase_diagrams.png` |
| 9 | The decisive test | jump threshold at 90° vs 180°: model vs experiment | Luiz | 1:30 | paper 4F/G + `fig4G_jump_threshold.png` |
| 10 | Fig. 2: competition | laser creates a bump, the old one dies | Elizabeth | 1:15 | paper 2C/D + `fig2_competition.png` |
| 11 | Fig. 3: drift | gradual drift → not winner-take-all | Elizabeth | 1:15 | paper 3B/D + `fig3_drift.png` |
| 12 | What we learned / limitations | what matched; our own choices (WTA params, noise, time in units of τ) | Elizabeth | 1:30 | `results/RESULTS_LOG.md` |
| 13 | Conclusions + outlook | local excitation + global inhibition; connectome; how the bump is rotated (P-EN) | Elizabeth | 1:00 | — |
| 14 | Thanks / questions | | all | — | — |
| | | | | **≈ 17–18 min** | |

Story: **Julia** sets up the question and the fly → **Luiz** shows the model and how jump/flow tells local from global → **Elizabeth** shows the other perturbation experiments that support the same conclusion, then wraps up. Only two handovers.

## Likely questions (prepare answers, owner Elizabeth)
Each answer has a **Say** line (short, for speaking) and a **Behind it** section (reasoning for follow-up questions).

### 1. Why is it called an *attractor*? What is attracted to what?
**Say:** "The network's activity is attracted to a bump shape. Whatever state the network starts from, the activity settles into a single bump. A bump can sit at any position, so the stable states form a ring."

**Behind it:** "Attractor" is a term from dynamical systems. The state of the network is the list of all firing rates, the equation moves that state over time, and an attractor is a state the network settles into and returns to after a small push. Two kinds of push matter:
- *Changing the bump's shape or height* (making it wider, adding a small second bump): the network pulls the shape back. Local excitation rebuilds the bump and global inhibition removes anything extra. This is the "attracting" part.
- *Sliding the bump sideways*: nothing pushes it back, because every position is equally stable. This is why any heading can be stored, and also why noise makes the bump drift slowly (Fig. 3): noise moves the bump sideways and nothing corrects it.

Follow-up: the network also has a second attractor, the near-silent state. This is why too much noise (the notebook finds the bump lost from about 0.08 × bump peak) destroys the bump instead of moving it.

### 2. Why can't you just look at the anatomy to decide local vs global?
**Say:** "In 2017, anatomy showed which neurons' branches overlap, but not how strong the connections are or whether they excite or inhibit. The inhibition also has to pass through other cell types. The authors therefore tested how the network behaves, which reflects the effective connectivity."

**Behind it:**
- Light-microscopy anatomy shows where neurons project, not individual synapses. Overlapping branches do not imply a connection.
- E-PG (ellipsoid body–protocerebral bridge–gall) neurons are excitatory, so the "global inhibition" in the model must come from other cells, such as inhibitory neurons of the protocerebral bridge or ring neurons. The single connectivity matrix W in the model is the *net* effect of a whole circuit, which cannot be read off the anatomy of one cell type.
- Jump versus flow, competition and drift test the circuit's function directly.

Follow-up: the synapse-level wiring diagram came later (Hulse et al. 2021). This is the "outlook" on the conclusions slide. Whether the real inhibition is perfectly flat is an open question and should be presented as such.

### 3. The model has no real time units: how is it compared with experiments?
**Say:** "Speeds are not compared. The comparisons use quantities that do not depend on units: whether there is one bump or two, flow versus jump, ratios such as old-bump activity during the laser divided by activity before it, and input strength relative to the bump's own height. The paper compares its model to the data in the same way."

**Behind it:** τ (tau) is the time constant of a single neuron in the rate model. Converting to seconds would require choosing and fitting a value for τ, for example from how fast the bump follows a visual cue. This was not done. The calcium indicator (GCaMP) also slows the measured signal. Statements such as "the simulated drift is slower than in flies" are therefore not meaningful in absolute terms, which is stated on the limitations slide. The normalized bump amplitude on the y-axis of Fig. 4D is the clearest example of a unit-free comparison.

### 4. What would happen with two equal stimuli at the same time?
The paper does not test this. It was run in the model (local model, N = 64, settled bump at 0°, two equal lasers of 3 × bump peak for 5 τ, noise 0.02 × bump peak, 20 trials per setup, seed 0):

| Lasers at | While the lasers are on | After they switch off |
|---|---|---|
| 90° and 270° (opposite sides) | 2 bumps (20/20 trials) | 1 bump, at one of the two sites (9 trials at 90°, 11 at 270°) |
| 135° and 225° (90° apart) | 2 bumps (20/20) | 1 bump, at one of the two sites (11 near 135°, 9 near 225°) |
| 158° and 202° (about 45° apart) | 2 bumps (20/20) | 1 bump, in the middle at about 180° (19/20; the other at 170°) |

**Say:** "This was simulated. While both lasers are on, strong input can hold two bumps. As soon as they switch off, only one survives. If the lasers are far apart, which one wins is a coin flip decided by noise. If they are close, the two bumps merge into one in the middle. This is a model prediction, not something the paper measured."

**Behind it:** Global inhibition does not allow two bumps without input holding them up, and with equal lasers there is nothing to prefer one over the other, so tiny random differences decide (like a ball balanced on a hilltop between two valleys). When the lasers are closer than about one bump width, local excitation joins the two bumps into one.

### 5. How does the bump *move* when the fly turns (not covered by this paper)?
**Say:** "Not in this paper. Two papers from the same year (Turner-Evans et al. 2017, Green et al. 2017) showed that another cell type, P-EN (protocerebral bridge–ellipsoid body–noduli) neurons, does it. They receive information about how fast the fly is turning and connect back onto E-PG neurons shifted to one side. When the fly turns, they excite one edge of the bump, so the bump flows in the turning direction."

**Behind it:** This links to Luiz's part: pushing the bump from one side with a small, nearby input is the "flow" case of Fig. 4. There are two sets of P-EN neurons, one per turning direction, shifted in opposite directions around the ring. This is how the heading is updated in the dark, which the bump does not do by itself (Fig. 1).

## Rehearsal log
| Date | Total time | Too long | Unclear | Fix by |
|---|---|---|---|---|
| Thu 10 Dec | | | | |
| Mon 14 Dec | | | | |
