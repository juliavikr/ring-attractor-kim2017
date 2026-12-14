"""
TASK (owner: Elizabeth, with Luiz as reviewer) - model version of Fig. 3 (B-D)

    python scripts/fig3_drift.py

The experiment: after the laser creates an artificial bump and is switched
off (in darkness), the bump stays for a while and then slowly DRIFTS to
nearby positions. It never jumps to random far-away places.
Why it matters: a winner-take-all (WTA) network would make the bump
disappear / reappear at random positions. Gradual drift = neighbours excite
each other = ring attractor (paper fig. S3E vs Fig. 3B-D).

Steps:
  [ ] 1. Local model, N=64: settle a bump, then run 30 noisy trials at once
         (u0 = np.tile(u_bump, (30, 1))) with
             rm.simulate(..., T=600, dt=0.005, noise_std=0.04 * peak)
         Hint (checked): the bump survives and drifts ~5-35 deg over 600 tau,
         in small steps. Noise >= 0.1 * peak KILLS the bump. Try it, and
         explain why on a slide (the network has a second, near-silent
         stable state).
  [ ] 2. Plot the PVA position of every trial over time (like Fig. 3B top,
         one coloured line per trial).
  [ ] 3. Fig. 3D: split time into bins (e.g. every 5 tau), compute the drift
         distance |wrap_angle(pos[k+1] - pos[k])| and plot its histogram.
  [ ] 4. Same with the WTA model ('wta'; start from one active neuron:
         u0 = 2.0 at neuron 0, 0 elsewhere). For WTA use rm.bump_peak(U)
         instead of the PVA. Find a noise level where the winner switches
         now and then. Compare the two histograms: small steps vs jumps.
         WARNING: WTA is touchy. Scan noise_std from 0.005 to 0.03 (x2.0).
  [ ] 5. Save figures/fig3_drift.png

Slide questions:
  - What in the connectivity makes drift gradual?
  - The model's noise is a stand-in for what in the real fly?
"""
import os
import sys

import matplotlib.pyplot as plt  # noqa: F401
import numpy as np  # noqa: F401

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ring_model as rm  # noqa: E402,F401

N = 64
rng = np.random.default_rng(42)   # fixed seed -> reproducible figures

FIG_DIR = os.path.join(os.path.dirname(__file__), "..", "figures")
T, N_TRIALS, BIN = 600.0, 30, 5.0          # BIN = time between samples (tau)
REC = int(BIN / 0.005)


def local_trials(noise_rel=0.04):
    """Steps 1-2: 30 noisy trials of the local model after a 'laser' bump."""
    W = rm.make_connectivity("local", N=N)
    u_bump = rm.settle_bump(W, center=np.pi)     # artificial bump at 180 deg
    peak = u_bump.max()
    t, U = rm.simulate(W, np.tile(u_bump, (N_TRIALS, 1)), np.zeros(N), T=T,
                       noise_std=noise_rel * peak, record_every=REC, rng=rng)
    pva, amp = rm.population_vector(U)           # (n_rec, trials)
    alive = U.max(axis=2) > 0.3 * peak
    return t, pva, alive


def wta_trials(noise_std):
    """Step 4: same experiment in the WTA model (winner starts at neuron 0)."""
    W = rm.make_connectivity("wta", N=N)
    u0 = np.zeros(N)
    u0[0] = 2.0
    t, U = rm.simulate(W, np.tile(u0, (N_TRIALS, 1)), np.zeros(N), T=T,
                       noise_std=noise_std, record_every=REC, rng=rng)
    alive = U.max(axis=2) > 0.5                  # a winner still exists
    return t, rm.bump_peak(U), alive


def steps(pos, alive):
    """Drift distance (deg) between consecutive samples, only where the bump
    is alive at both times (Fig. 3D)."""
    d = np.abs(rm.wrap_angle(pos[1:] - pos[:-1]))
    return np.degrees(d[alive[1:] & alive[:-1]])


if __name__ == "__main__":
    os.makedirs(FIG_DIR, exist_ok=True)

    # ---- local model -------------------------------------------------
    t, pva, alive = local_trials(0.04)
    d_loc = steps(pva, alive)
    net = np.degrees(np.abs(rm.wrap_angle(pva[-1] - pva[0])))
    print(f"local: bump alive in {alive[-1].sum()}/{N_TRIALS} trials at the end; "
          f"net drift over {T:.0f} tau: median {np.median(net):.0f} deg, "
          f"max {net.max():.0f} deg; per-{BIN:g}-tau step: "
          f"median {np.median(d_loc):.1f}, max {d_loc.max():.1f} deg")

    # too much noise kills the bump (explain on a slide)
    _, _, alive_hi = local_trials(0.10)
    print(f"local, noise 0.10 x peak: bump alive in {alive_hi[-1].sum()}/"
          f"{N_TRIALS} trials at the end")

    # ---- WTA model: scan noise, keep the level with most winner switches
    best = None
    for ns in [0.005, 0.01, 0.014, 0.018, 0.02, 0.022, 0.024, 0.028]:
        tw, pk, al = wta_trials(ns)
        sw = int((steps(pk, al) > 0).sum())
        print(f"wta noise {ns:.3f}: winner switches while alive = {sw}, "
              f"alive at end = {al[-1].sum()}/{N_TRIALS}")
        if best is None or sw > best[0]:
            best = (sw, ns, tw, pk, al)
    sw, ns_w, tw, pk_w, al_w = best
    d_wta = steps(pk_w, al_w)

    # ---- figure ---------------------------------------------------------
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    cols = plt.cm.viridis(np.linspace(0, 1, N_TRIALS))
    for ax, tt, pos, al, name in [
            (axes[0, 0], t, pva, alive, "local model (noise 0.04 x peak)"),
            (axes[0, 1], tw, pk_w, al_w, f"WTA model (noise {ns_w:g})")]:
        for k in range(N_TRIALS):
            y = np.degrees(pos[:, k]).copy()
            y[~al[:, k]] = np.nan
            ax.plot(tt, y, ".", ms=2, color=cols[k])
        ax.set_ylim(-180, 180)
        ax.set_xlabel(r"time ($\tau$)")
        ax.set_ylabel("bump position (deg)")
        ax.set_title(name + (" (cf. Fig. 3B)" if ax is axes[0, 0]
                             else " (cf. fig. S3E)"), fontsize=10)
    bins = np.arange(0, 181, 5)
    axes[1, 0].hist(d_loc, bins=bins, color="tab:blue")
    axes[1, 0].set_title(f"local: drift per {BIN:g} tau (cf. Fig. 3D)", fontsize=10)
    axes[1, 1].hist(d_wta, bins=bins, color="tab:red")
    axes[1, 1].set_title(f"WTA: change per {BIN:g} tau (winner never moves; "
                         "collapses at higher noise)", fontsize=10)
    for ax in axes[1]:
        ax.set_xlabel("distance moved (deg)")
        ax.set_ylabel("count")
        ax.set_yscale("log")
    fig.suptitle("Model version of Kim et al. 2017, Fig. 3: drift of an "
                 "artificial bump in the dark")
    fig.tight_layout()
    path = os.path.join(FIG_DIR, "fig3_drift.png")
    fig.savefig(path, dpi=150)
    print("saved", path)
