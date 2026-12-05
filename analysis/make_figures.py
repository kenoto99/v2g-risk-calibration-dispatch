"""Regenerates fig_tradeoff.pdf and fig_ledger.pdf for the EPSR manuscript.
Usage: python make_figures.py <folder with fear_*_500_100_*.npz>   (the v555 folder of the reproduction archive)
Fonts: Times New Roman if installed, otherwise a Times clone (TeX Gyre Termes / Liberation Serif)."""
import sys, pathlib, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(__file__).resolve().parent
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "TeX Gyre Termes", "Liberation Serif"],
    "mathtext.fontset": "stix", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False, "axes.spines.right": False,
    "xtick.direction": "out", "ytick.direction": "out", "legend.frameon": False, "axes.titlelocation": "left",
    "savefig.dpi": 400, "savefig.bbox": "tight", "pdf.fonttype": 42})
conds = [("ac_engine", "0.3", "33-bus\n$\\sigma$ = 30%"), ("ac69", "0.2", "69-bus\n$\\sigma$ = 20%"), ("ac69", "0.3", "69-bus\n$\\sigma$ = 30%")]
Z = [np.load(R / f"fear_{n}_500_100_{e}.npz") for n, e, _ in conds]
names = ["C1", "C2", "C3", "C4"]
col = {"C1": "#4D4D4D", "C3": "#BDBDBD", "C2": "#08519C", "C4": "#9ECAE1"}; hat = {"C1": "", "C3": "", "C2": "////", "C4": "////"}
leg = {"C1": "C1: fixed power, no margin", "C2": "C2: fixed power, state-dependent margin",
       "C3": "C3: variable power, no margin", "C4": "C4: variable power, state-dependent margin"}
BUDGET = 1e-3; W = 7.48  # 190 mm
# Fig. 2: (a) exceedance days, (b) distribution of daily gross export
fig, axs = plt.subplots(1, 2, figsize=(W, 2.9), gridspec_kw=dict(wspace=0.28)); wb = 0.19
for i, nm in enumerate(names):
    axs[0].bar(np.arange(3) + (i - 1.5) * wb, [int((z["realized"][i] > BUDGET + 1e-10).sum()) for z in Z], wb * 0.92,
               color=col[nm], hatch=hat[nm], edgecolor="black", linewidth=0.5, label=leg[nm])
    data = [z["daily"][i, :, 4] for z in Z]; pos = np.arange(3) + (i - 1.5) * wb
    bp = axs[1].boxplot(data, positions=pos, widths=wb * 0.85, patch_artist=True, manage_ticks=False,
        flierprops=dict(marker="o", markersize=2.2, markerfacecolor="none", markeredgewidth=0.4),
        medianprops=dict(color="black", linewidth=0.9), boxprops=dict(linewidth=0.5), whiskerprops=dict(linewidth=0.5), capprops=dict(linewidth=0.5))
    for b in bp["boxes"]: b.set(facecolor=col[nm], hatch=hat[nm])
    axs[1].plot(pos, [x.mean() for x in data], "D", ms=3, mfc="white", mec="black", mew=0.6, zorder=5)
for ax, lab, yl in zip(axs, ["(a)", "(b)"], ["Days exceeding risk budget (of 100)", "Gross V2G export (kWh/day)"]):
    ax.set_xticks(range(3)); ax.set_xticklabels([c[2] for c in conds]); ax.set_ylabel(yl)
    ax.text(-0.16, 1.02, lab, transform=ax.transAxes, fontweight="bold", fontsize=10)
axs[0].set_ylim(0, 50); axs[1].set_ylim(bottom=-8)
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.09), handlelength=1.6, columnspacing=1.5)
fig.savefig(OUT / "fig_tradeoff.pdf"); plt.close(fig)
# Fig. 3: empirical CDF of the realized daily ledger, C1 and C4
fig, axs = plt.subplots(1, 3, figsize=(W, 2.6), sharey=True, gridspec_kw=dict(wspace=0.12))
for k, (z, c, ax) in enumerate(zip(Z, conds, axs)):
    for i, nm, ls, cl, lw in [(0, "C1", "-", "#4D4D4D", 1.1), (3, "C4", "--", "#08519C", 1.4)]:
        x = np.sort(z["realized"][i]); ax.step(np.r_[0, x, 0.1], np.r_[0, np.arange(1, 101) / 100, 1], where="post", ls=ls, color=cl, lw=lw, label=leg[nm])
    ax.axvline(BUDGET, color="black", lw=0.7, ls=":"); ax.set_xscale("symlog", linthresh=1e-4, linscale=0.6); ax.set_xlim(0, 0.1)
    ax.set_xticks([0, 1e-4, 1e-3, 1e-2, 1e-1]); ax.set_xticklabels(["0", "$10^{-4}$", "$10^{-3}$", "$10^{-2}$", "$10^{-1}$"])
    ax.set_title("(%s) " % "abc"[k] + c[2].replace("\n", ", ")); ax.set_ylim(0, 1.02)
axs[0].set_ylabel("Fraction of days"); axs[0].annotate("budget", xy=(BUDGET, 0.08), xytext=(1.5e-3, 0.08), fontsize=7, va="center")
axs[1].set_xlabel("Realized daily incremental risk ledger (p.u.)")
h, l = axs[0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.08), handlelength=2.4, columnspacing=2)
fig.savefig(OUT / "fig_ledger.pdf"); plt.close(fig)
print("written:", OUT / "fig_tradeoff.pdf", OUT / "fig_ledger.pdf")
