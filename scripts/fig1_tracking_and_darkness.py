"""
Fig. 1 (owner: Julia): the bump TRACKS a visual cue and PERSISTS in darkness
==========================================================================

Model version of Kim et al. (2017) Fig. 1G-H (example trial) and
Fig. 1I-K (summary numbers).

    python scripts/fig1_tracking_and_darkness.py          (~20 s)

It makes three pictures in figures/:

  fig1_tracking_and_darkness.png   <- Fig. 1G-H: one simulated "fly"
        row 1: activity of every ring neuron over time (the bump)
        row 2: bump position (PVA, red) vs. the fly's heading (blue)
        row 3: the same angles "unwrapped" (no jumps at +-180 deg)

  fig1IJK_summary.png              <- Fig. 1I-K: 10 simulated flies
        number of bumps, bump width, and PVA-heading correlation,
        with the cue visible ("visual") and in darkness

  fig1_darkness_drift.png          <- Step 5: noise in darkness
        20 trials in darkness: the bump slowly drifts, but its height
        stays the same and it never splits or disappears

THE STORY IN THREE SENTENCES (for the slide)
--------------------------------------------
1. With the lights on, the bump follows the fly's heading, just a bit late.
2. When the lights go off, the bump stays: it no longer follows the turns,
   but it does not fade away either (persistence = the attractor).
3. Neural noise makes it wander slowly in darkness, like in the real fly,
   but there is always exactly one bump.

HOW THE SIMULATION WORKS (plain words)
--------------------------------------
* 64 model neurons on a ring, local connectivity (local excitation + flat
  inhibition: the paper's winning model), from src/ring_model.py.
* The fly turns randomly (a "random walk" of its heading).
* While the lights are on, the bright bar is a weak, broad input bump on
  the ring at the position given by the heading.
* At t = T_VISUAL the lights go off: the input is zero, but the fly keeps
  turning (so we can test whether the bump still follows; it shouldn't).
* Small noise is added to the neurons the whole time (real neurons are
  noisy). With the lights on the cue keeps correcting the bump; in darkness
  nothing corrects it, so it drifts.

Time is in units of tau (the neurons' time constant), like in the rest of
the project. We do not claim real seconds.
"""
import os
import sys

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ring_model as rm  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
FIG_DIR = os.path.join(ROOT, "figures")
os.makedirs(FIG_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# PARAMETERS: every knob in one place
# ---------------------------------------------------------------------------
N = 64                # number of model neurons on the ring
MODEL = "local"       # connectivity: 'local' (paper's winner) or 'global'
DT = 0.005            # integration time step (tau)
RECORD_EVERY = 20     # store the state every 20 steps = every 0.1 tau

T_VISUAL = 60.0       # lights on for this long (tau)
T_DARK = 60.0         # then darkness for this long (tau)

CUE_STRENGTH = 1.0    # bar input peak, in units of the bump's own peak
CUE_WIDTH = 1.0       # bar input width parameter (broad, as in Tutorial 01)

TURN_STEP_STD = 0.10  # random walk: size of one heading step (rad) ...
TURN_STEP_EVERY = 0.1  # ... taken every 0.1 tau

NOISE = 0.04          # noise strength, in units of the bump peak
                      # (bigger than ~0.1 kills the bump: see ring_model.py)

N_FLIES = 10          # simulated flies for the summary (Fig. 1I-K)
N_DARK_TRIALS = 20    # trials for the darkness-drift figure (step 5)
T_DRIFT = 200.0       # length of those darkness trials (tau)


# ---------------------------------------------------------------------------
# STEP 1 + 2: the core simulation, with a random-walk heading
# ---------------------------------------------------------------------------
W = rm.make_connectivity(MODEL, N=N)
THETA = rm.ring_angles(N)               # preferred angle of each neuron
U_BUMP = rm.settle_bump(W, center=0.0)  # a ready-made bump, centred at 0
PEAK = U_BUMP.max()                     # height of a "natural" bump


def random_walk_heading(T, rng):
    """
    STEP 2. The fly's heading as a random walk: every TURN_STEP_EVERY tau it
    turns a little to the left or right (a random amount, normal distribution).
    Returns the times and headings (rad, NOT wrapped, so 3*pi = 1.5 turns).
    """
    t_steps = np.arange(0.0, T + TURN_STEP_EVERY, TURN_STEP_EVERY)
    steps = rng.normal(0.0, TURN_STEP_STD, size=len(t_steps))
    steps[0] = 0.0                      # start facing 0 rad, where the bump is
    return t_steps, np.cumsum(steps)


def run_trial(T_visual=T_VISUAL, T_dark=T_DARK, noise=NOISE, seed=0,
              cue_strength=CUE_STRENGTH):
    """
    STEP 1. One trial: lights on for T_visual, then darkness for T_dark.

    Returns
    -------
    t       : (n,) times (tau)
    U       : (n, N) firing rates of all neurons
    heading : (n,) the fly's true heading (rad, unwrapped) - it keeps
              turning in darkness too
    cue     : (n,) the visible bar position = heading while the lights are
              on, NaN in darkness (nothing to see)
    """
    rng = np.random.default_rng(seed)
    T = T_visual + T_dark
    t_walk, walk = random_walk_heading(T, rng)

    def visual_input(t):
        if t >= T_visual:                         # lights off
            return np.zeros(N)
        bar = np.interp(t, t_walk, walk)          # where the bar is now
        return cue_strength * PEAK * rm.von_mises(THETA, bar, 1 / CUE_WIDTH**2)

    t, U = rm.simulate(W, U_BUMP, visual_input, T=T, dt=DT,
                       noise_std=noise * PEAK, record_every=RECORD_EVERY,
                       rng=rng)
    heading = np.interp(t, t_walk, walk)
    cue = np.where(t < T_visual, heading, np.nan)
    return t, U, heading, cue


# ---------------------------------------------------------------------------
# Read-outs: measured the way the experimenters did
# ---------------------------------------------------------------------------
def to_16_rois(U):
    """
    The paper sees the ring through 16 imaging regions (ROIs, Fig. 1E-F).
    We average our 64 neurons in groups of 4 -> 16 'ROIs'. Counting bumps on
    these, like the paper, ignores tiny one-neuron noise wiggles.
    """
    U = np.asarray(U)
    return U.reshape(*U.shape[:-1], 16, U.shape[-1] // 16).mean(axis=-1)


def n_bumps(U):
    """Number of bumps in each frame (Fig. 1I), counted on the 16 ROIs."""
    return np.array([rm.count_bumps(frame) for frame in to_16_rois(U)])


def width_deg(U, rel=0.10):
    """
    Bump width in each frame (Fig. 1J): how much of the ring is clearly
    active (above 10% of that frame's peak), in degrees.
    (The paper uses the full width at half maximum of the calcium signal;
    see results/RESULTS_LOG.md for why our numbers differ a bit.)
    """
    U = np.asarray(U)
    return (U > rel * U.max(axis=-1, keepdims=True)).sum(axis=-1) * 360 / U.shape[-1]


def circ_corr(a, b):
    """
    Circular correlation between two angle time series (Fig. 1K).
    Same idea as the normal correlation, but for angles: +1 = they move
    together, 0 = unrelated. (Jammalamadaka-SenGupta formula.)
    """
    a_mean = np.angle(np.exp(1j * a).mean())
    b_mean = np.angle(np.exp(1j * b).mean())
    sa, sb = np.sin(a - a_mean), np.sin(b - b_mean)
    return (sa * sb).sum() / np.sqrt((sa**2).sum() * (sb**2).sum())


def measure_lag(t, pva, heading, max_lag=10.0):
    """
    How far (in tau) the bump lags behind the cue: shift the heading forward
    in time until it lines up best with the bump position.
    """
    dt = t[1] - t[0]
    lags = np.arange(0, int(max_lag / dt))
    err = [np.abs(rm.wrap_angle(pva[k:] - heading[:len(heading) - k])).mean()
           for k in lags]
    return lags[int(np.argmin(err))] * dt


def summary(t, U, heading, t_split=T_VISUAL, skip=5.0):
    """
    STEP 4. The paper's numbers for the visual and the darkness part.
    `skip` tau after each start are left out, so the network has settled.
    """
    pva, _ = rm.population_vector(U)
    parts = {"visual": (t > skip) & (t < t_split),
             "dark": t > t_split + skip}
    out = {}
    for name, m in parts.items():
        out[name] = {
            "n_bumps": n_bumps(U[m]).mean(),
            "width_deg": width_deg(U[m]).mean(),
            "corr": circ_corr(pva[m], rm.wrap_angle(heading[m])),
            "error_deg": np.degrees(np.abs(rm.wrap_angle(pva[m] - heading[m]))).mean(),
        }
    out["visual"]["lag_tau"] = measure_lag(t[parts["visual"]], pva[parts["visual"]],
                                           heading[parts["visual"]])
    return out


# ---------------------------------------------------------------------------
# STEP 3: the 3-row figure, like Fig. 1G-H
# ---------------------------------------------------------------------------
def break_at_wraps(y):
    """Insert NaN where an angle wraps from +pi to -pi, so the line isn't
    drawn straight across the whole plot."""
    y = np.array(y, dtype=float)
    y[1:][np.abs(np.diff(y)) > np.pi] = np.nan
    return y


def plot_fig1G(t, U, heading, cue, stats, path):
    pva, _ = rm.population_vector(U)
    dark = t >= T_VISUAL
    fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True,
                             gridspec_kw={"height_ratios": [1.3, 1, 1]})

    # Row 1: the bump. Roll by N/2 so the y axis runs from -pi to pi.
    ax = axes[0]
    im = ax.imshow(np.roll(U, N // 2, axis=1).T, aspect="auto", origin="lower",
                   cmap="Blues", extent=[t[0], t[-1], -np.pi, np.pi])
    ax.plot(t, break_at_wraps(pva), color="#d62728", lw=1)
    ax.set_ylabel("neuron\n(preferred angle, rad)")
    ax.set_yticks([-np.pi, 0, np.pi], [r"$-\pi$", "0", r"$\pi$"])
    ax.set_title("Activity of the ring: one bump (red line = PVA estimate)")
    fig.colorbar(im, ax=axes, location="right", shrink=0.3, anchor=(0, 1),
                 label="firing rate")

    # Row 2: bump position vs heading, wrapped to (-pi, pi]
    ax = axes[1]
    ax.plot(t, break_at_wraps(rm.wrap_angle(cue)), color="#1f77b4", lw=2,
            label="visual cue = fly heading")
    ax.plot(t, break_at_wraps(np.where(dark, rm.wrap_angle(heading), np.nan)),
            color="#1f77b4", lw=1.5, ls=":", label="fly heading in darkness (cue invisible)")
    ax.plot(t, break_at_wraps(pva), color="#d62728", lw=1.5, label="PVA estimate (bump)")
    ax.set_ylabel("angle (rad)")
    ax.set_yticks([-np.pi, 0, np.pi], [r"$-\pi$", "0", r"$\pi$"])
    ax.set_title("Bump position vs heading")
    ax.legend(loc="lower left", fontsize=8, ncol=3)

    # Row 3: unwrapped = total rotation, easier to follow by eye
    ax = axes[2]
    ax.plot(t, heading, color="#1f77b4", lw=2, label="fly heading")
    ax.plot(t, np.unwrap(pva), color="#d62728", lw=1.5, label="PVA estimate (bump)")
    ax.set_ylabel("rotation (rad)")
    ax.set_xlabel(r"time ($\tau$)")
    ax.set_title("Same, unwrapped (total rotation)")
    ax.legend(loc="lower left", fontsize=8)

    for ax in axes:
        ax.axvspan(T_VISUAL, t[-1], color="k", alpha=0.10, lw=0)
    axes[0].text(T_VISUAL + 1, 2.5, "darkness", fontsize=10)
    axes[0].text(1, 2.5, "lights on", fontsize=10)

    v = stats["visual"]
    fig.suptitle("Model version of Kim et al. 2017, Fig. 1G-H.  "
                 f"Lights on: bump follows the cue (corr = {v['corr']:.2f}, "
                 f"lag = {v['lag_tau']:.1f} τ).  Darkness: bump stays, fly keeps turning.",
                 fontsize=11)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------------------
# STEP 4: summary over 10 simulated flies, like Fig. 1I-K
# ---------------------------------------------------------------------------
def plot_fig1IJK(all_stats, path):
    conds = ["visual", "dark"]
    panels = [("n_bumps", "Number of bumps", "I", (0.9, 1.5)),
              ("width_deg", "Bump width (deg)", "J", (0, 180)),
              ("corr", "Correlation of\nPVA vs heading", "K", (-1, 1))]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    rng = np.random.default_rng(1)
    for ax, (key, label, letter, ylim) in zip(axes, panels):
        for c, cond in enumerate(conds):
            vals = np.array([s[cond][key] for s in all_stats])
            x = c + rng.uniform(-0.12, 0.12, len(vals))   # spread dots sideways
            ax.plot(x, vals, "o", color="0.5", ms=5)
            sem = vals.std(ddof=1) / np.sqrt(len(vals))
            ax.errorbar(c + 0.32, vals.mean(), yerr=sem, fmt="s", color="k",
                        capsize=4, ms=6)
        ax.set_xticks([0, 1], ["Visual cue", "Darkness"])
        ax.set_xlim(-0.5, 1.6)
        ax.set_ylim(*ylim)
        ax.set_ylabel(label)
        ax.set_title(f"Fig. 1{letter}")
        if key == "corr":
            ax.axhline(0, color="k", lw=0.5)
    fig.suptitle(f"{len(all_stats)} simulated flies (grey dots); black = mean ± SEM",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------------------
# STEP 5: noise in darkness -> slow drift, no disappearance
# ---------------------------------------------------------------------------
def darkness_drift(n_trials=N_DARK_TRIALS, T=T_DRIFT, noise=NOISE, seed=0):
    """
    Start n_trials copies of the same bump at 0 rad in darkness (no input)
    and let noise act. All trials are simulated at once (a 'batch').
    """
    u0 = np.tile(U_BUMP, (n_trials, 1))
    t, U = rm.simulate(W, u0, np.zeros(N), T=T, dt=DT, noise_std=noise * PEAK,
                       record_every=100, rng=np.random.default_rng(seed))
    pva, _ = rm.population_vector(U)            # (n_time, n_trials)
    drift = np.unwrap(pva, axis=0)              # displacement from 0 rad
    # one noise-free trial for comparison
    t0, U0 = rm.simulate(W, U_BUMP, np.zeros(N), T=T, dt=DT, record_every=100)
    drift0 = np.unwrap(rm.population_vector(U0)[0])
    bumps = np.array([n_bumps(U[:, k]) for k in range(n_trials)]).T
    return t, U, drift, t0, drift0, bumps


def plot_drift(t, U, drift, t0, drift0, bumps, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    ax = axes[0]
    ax.plot(t, np.degrees(drift), color="#d62728", lw=0.8, alpha=0.5)
    rms = np.degrees(np.sqrt((drift**2).mean(axis=1)))
    ax.plot(t, rms, "k", lw=2, label="typical distance (RMS)")
    ax.plot(t, -rms, "k", lw=2)
    ax.plot(t0, np.degrees(drift0), color="#1f77b4", lw=2, label="no noise")
    ax.set_xlabel(r"time in darkness ($\tau$)")
    ax.set_ylabel("bump position (deg)")
    ax.set_title(f"{drift.shape[1]} noisy trials: slow, random drift")
    ax.legend(loc="upper left", fontsize=8)

    ax = axes[1]
    peaks = U.max(axis=2) / PEAK                 # (n_time, n_trials)
    ax.fill_between(t, peaks.min(axis=1), peaks.max(axis=1), color="#d62728",
                    alpha=0.25, lw=0, label="range over trials")
    ax.plot(t, peaks.mean(axis=1), color="#d62728", lw=2, label="mean")
    ax.axhline(1, color="#1f77b4", lw=1.5, ls="--", label="noise-free bump")
    ax.set_ylim(0, 1.5)
    ax.set_xlabel(r"time in darkness ($\tau$)")
    ax.set_ylabel("bump height\n(1 = noise-free bump)")
    ax.set_title(f"...but it never fades: bumps per frame = {bumps.mean():.2f}")
    ax.legend(loc="lower right", fontsize=8)
    fig.suptitle("Step 5: noise in darkness (cf. paper: bump persists but drifts, Fig. 1H, Fig. 3)",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print("saved", path)


# ---------------------------------------------------------------------------
# Run everything and print the numbers in plain words
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print(f"Model: {MODEL}, N = {N}, bump peak = {PEAK:.3f}, noise = {NOISE} x peak")

    # Steps 1-3: one example fly
    t, U, heading, cue = run_trial(seed=0)
    stats = summary(t, U, heading)
    plot_fig1G(t, U, heading, cue, stats,
               os.path.join(FIG_DIR, "fig1_tracking_and_darkness.png"))

    # Step 4: many flies
    all_stats = [summary(*run_trial(seed=s)[:3]) for s in range(N_FLIES)]
    plot_fig1IJK(all_stats, os.path.join(FIG_DIR, "fig1IJK_summary.png"))

    # What sets the lag? Same trial without noise, three cue strengths.
    print("\nLag of the bump behind the cue (no noise), by cue strength:")
    for strength in [0.5, 1.0, 2.0]:
        tt, UU, hh, _ = run_trial(T_dark=0.0, noise=0.0, seed=0,
                                  cue_strength=strength)
        m = tt > 5
        lag = measure_lag(tt[m], rm.population_vector(UU)[0][m], hh[m])
        print(f"  cue strength {strength:3.1f} x bump peak -> lag {lag:.1f} tau")

    # Step 5: drift in darkness
    res = darkness_drift()
    plot_drift(*res, os.path.join(FIG_DIR, "fig1_darkness_drift.png"))
    t_d, _, drift, *_ = res
    bumps = res[-1]

    # The numbers for the slide
    print("\nSummary over", N_FLIES, "simulated flies (mean ± SD):")
    for cond in ["visual", "dark"]:
        line = []
        for key, fmt in [("n_bumps", "{:.2f}"), ("width_deg", "{:.0f} deg"),
                         ("corr", "{:.2f}"), ("error_deg", "{:.0f} deg")]:
            v = np.array([s[cond][key] for s in all_stats])
            line.append(f"{key} = " + fmt.format(v.mean()) + " ± " + fmt.format(v.std()))
        print(f"  {cond:6s}: " + ", ".join(line))
    lags = np.array([s["visual"]["lag_tau"] for s in all_stats])
    print(f"  lag behind the cue (lights on): {lags.mean():.1f} ± {lags.std():.1f} tau")
    for T_show in [50, 100, 200]:
        i = np.argmin(np.abs(t_d - T_show))
        print(f"  darkness drift after {T_show:3d} tau: typical {np.degrees(np.sqrt((drift[i]**2).mean())):.0f} deg")
    print(f"  bumps per frame in darkness: {bumps.mean():.3f} "
          f"(frames with 0 bumps: {(bumps == 0).mean():.1%})")
