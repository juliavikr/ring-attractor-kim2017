"""
TASK (owner: Elizabeth) - model version of paper Fig. 2 (C, D, F)

    python scripts/fig2_competition.py

The experiment: the fly already has a bump. The authors shine a laser
(optogenetics, CsChrimson) on ONE spot of the ring -> a new, artificial bump
appears there and the OLD bump disappears. When the laser is switched off,
the new bump stays (it is "adopted" by the network).
Interpretation: E-PG neurons compete through recurrent inhibition.

In the model, the laser = a strong, NARROW input at a chosen location:
    I = amp * rm.von_mises(th, stim_angle, 1 / width**2)

Steps:
  [ ] 1. Settle a bump at 0 (rm.settle_bump). Switch the stimulus on at
         t = 2 for 5 tau at stim_angle = pi, then off. Simulate 30 tau.
         Hint (checked): local model, N=64, width = 0.2, amp = 3 * bump peak
         -> the old bump dies and the new one survives after the laser.
  [ ] 2. Plot the heatmap + PVA (like Fig. 2C), and the activity at the
         STIMULATED neuron vs the OLD bump neuron over time (like Fig. 2D,
         red vs blue curves).
  [ ] 3. Fig. 2F: repeat for stim_angle in [pi/8, pi/4, pi/2, 3pi/4, pi]
         and plot "activity of old bump during stim / before stim" vs
         distance. (Careful at pi/8: the bump might just FLOW instead.)
  [ ] 4. Repeat step 1 with the GLOBAL model using the same amp. What
         happens? How strong must amp be for the global model?
         (Connect this to Fig. 4: the global model needs much more input.)
  [ ] 5. Save figures/fig2_competition.png

Slide questions:
  - Why does creating a new bump destroy the old one? Which term in W?
  - Why does the new bump survive after the laser is off?
"""
import os
import sys

import matplotlib.pyplot as plt  # noqa: F401
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ring_model as rm  # noqa: E402

N = 64
th = rm.ring_angles(N)


def stimulation_trial(model="local", stim_angle=np.pi, amp_rel=3.0,
                      width=0.2, t_on=2.0, t_off=7.0, T=30.0):
    W = rm.make_connectivity(model, N=N)
    u_bump = rm.settle_bump(W)
    I_stim = amp_rel * u_bump.max() * rm.von_mises(th, stim_angle, 1 / width**2)

    def inputs(t):
        # laser on during [t_on, t_off), off otherwise
        return I_stim if t_on <= t < t_off else np.zeros(N)

    t, U = rm.simulate(W, u_bump, inputs, T=T, record_every=20)
    return t, U, u_bump


def old_bump_suppression(model, stim_angle, amp_rel, t_on=2.0, t_off=7.0):
    """Fig. 2F quantity: activity of the OLD bump's centre neuron at the end
    of the stimulation, relative to its activity before stimulation."""
    t, U, u_bump = stimulation_trial(model, stim_angle, amp_rel,
                                     t_on=t_on, t_off=t_off, T=t_off + 1)
    k = np.searchsorted(t, t_off) - 1          # last sample while laser is on
    return U[k, 0] / u_bump[0]


def plot_trial(axes, model, amp_rel, stim_angle=np.pi, t_on=2.0, t_off=7.0):
    t, U, u_bump = stimulation_trial(model, stim_angle, amp_rel,
                                     t_on=t_on, t_off=t_off)
    stim_idx = int(round(stim_angle / (2 * np.pi) * N)) % N
    ax = axes[0]
    # roll by N/2 so the ring runs from -pi to pi, like the paper
    ax.imshow(np.roll(U, N // 2, axis=1).T, aspect="auto", origin="lower",
              cmap="Blues", extent=[t[0], t[-1], -np.pi, np.pi])
    pva, _ = rm.population_vector(U)
    ax.plot(t, pva, "r.", ms=2, label="PVA")
    ax.axvspan(t_on, t_off, color="orange", alpha=0.25, label="laser on")
    ax.set_ylabel("preferred angle (rad)")
    ax.set_title(f"{model} model (cf. Fig. 2C)\nlaser at "
                 f"{np.degrees(stim_angle):.0f} deg, amp = {amp_rel:g} x bump peak",
                 fontsize=10)
    ax.legend(loc="upper right", fontsize=7)
    ax = axes[1]
    ax.plot(t, U[:, stim_idx], "r", label="stimulated neuron")
    ax.plot(t, U[:, 0], "b", label="old-bump neuron")
    ax.axvspan(t_on, t_off, color="orange", alpha=0.25)
    ax.set_xlabel(r"time ($\tau$)")
    ax.set_ylabel("activity")
    ax.set_title("cf. Fig. 2D", fontsize=9)
    ax.legend(fontsize=7)
    return U


FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)
    AMP = {"local": 3.0, "global": 10.0}        # global needs much more input
    angles = [np.pi / 8, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi]

    fig = plt.figure(figsize=(13, 9))
    gs = fig.add_gridspec(2, 3, height_ratios=[2, 1])
    for col, model in enumerate(["local", "global"]):
        axes = [fig.add_subplot(gs[0, col]), fig.add_subplot(gs[1, col])]
        U = plot_trial(axes, model, AMP[model])
        print(f"{model}: bumps after laser = {rm.count_bumps(U[-1])}, "
              f"final PVA = {np.degrees(rm.population_vector(U[-1])[0]):.0f} deg")

    # Fig. 2F: old-bump suppression vs distance from the old bump
    ax = fig.add_subplot(gs[:, 2])
    for model, c in [("local", "tab:blue"), ("global", "tab:red")]:
        for amp, ls in [(AMP[model], "-")]:
            r = [old_bump_suppression(model, a, amp) for a in angles]
            print(model, "amp", amp, "suppression", np.round(r, 2))
            ax.plot(np.degrees(angles), r, "o" + ls, color=c,
                    label=f"{model} model (amp {amp:g})")
    ax.axhline(1, color="k", ls=":", lw=1)
    ax.set_xlabel("distance of laser from old bump (deg)")
    ax.set_ylabel("old-bump activity during laser / before")
    ax.set_title("cf. Fig. 2F")
    ax.legend(fontsize=8)
    fig.suptitle("Model version of Kim et al. 2017, Fig. 2: a new bump "
                 "replaces the old one")
    fig.tight_layout()
    path = os.path.join(FIG_DIR, "fig2_competition.png")
    fig.savefig(path, dpi=150)
    print("saved", path)

    # Step 4 numbers: how strong must the laser be for the global model?
    for model in ["local", "global"]:
        for amp in [1, 2, 3, 4, 6, 8, 10, 12]:
            t, U, _ = stimulation_trial(model, np.pi, amp)
            ok = abs(rm.wrap_angle(rm.population_vector(U[-1])[0] - np.pi)) < 0.2
            print(f"{model:6s} amp {amp:2d}: new bump adopted = {ok}")
