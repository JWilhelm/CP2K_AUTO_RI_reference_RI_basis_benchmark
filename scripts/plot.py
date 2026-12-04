# Figures of PR cp2k/cp2k#6775: current CP2K master vs PR, RI_AO_RATIO 3/4/5.
# Reads table_of_all_test_cases.txt (output of collect.py); writes n_ri_used.png and gw_gaps.png.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
rows = [l.split() for l in open("table_of_all_test_cases.txt") if l.strip() and not l.startswith("case")]
d = {}
for r in rows:
    d.setdefault(r[0], {})[r[1]] = r
names = {"2D_MoS2": "MoS$_2$", "2D_MoSe2": "MoSe$_2$", "2D_WS2": "WS$_2$", "2D_WSe2": "WSe$_2$", "Si": "Si", "Ge": "Ge",
         "AlP": "AlP", "LiCl": "LiCl", "CdTe_GTH_q20_q6": "CdTe", "BAs": "BAs", "GaAs_GTH_q21_q5": "GaAs"}
order = ["2D_MoS2", "2D_MoSe2", "2D_WS2", "2D_WSe2", "Si", "Ge", "AlP", "BAs", "LiCl", "CdTe_GTH_q20_q6", "GaAs_GTH_q21_q5"]
bases = [("SZ2", "aug-SZV-MOLOPT-GTH tier 2"), ("TZ2", "aug-TZVP-MOLOPT-GTH tier 2")]
cases = [(m, b, bl) for b, bl in bases for m in order if any(k.startswith(m + "_aug-" + b) for k in d)]
plt.rcParams.update({"font.size": 9, "font.family": "serif", "mathtext.fontset": "cm"})
style = {"m": dict(marker="o", color="tab:blue", label="current CP2K master"),
         "p": dict(marker="s", color="tab:red", ls="--", label="this PR")}


def value(c, run, col):
    return float(c[run][col]) if run in c and c[run][col] != "-" else None


def tick_step(lo, hi):
    for step in (1, 2, 5, 10, 20, 50, 100):
        if (hi - lo) / step <= 5:
            return step
    return 200


def panels(fname, col, ylabel, scale, ylim=None):
    ncol = 4
    nrow = (len(cases) + ncol - 1) // ncol
    fig, axes = plt.subplots(nrow, ncol, figsize=(7.0, 1.95 * nrow))
    for ax, (m, b, bl) in zip(axes.flat, cases):
        key = [k for k in d if k.startswith(m + "_aug-" + b)][0]
        c = d[key]
        for code in "mp":
            pts = [(n, value(c, code + str(n), col)) for n in (3, 4, 5)]
            pts = [(n, scale(v, c, code + str(n))) for n, v in pts if v is not None]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], ms=4, lw=1, **style[code])
        ax.set_xticks([3, 4, 5]); ax.set_xlim(2.7, 5.3)
        if ylim is None:
            lo, hi = ax.get_ylim()
            if hi - lo < 10:
                mid = 0.5*(lo + hi)
                lo, hi = mid - 5, mid + 5
        else:
            lo, hi = ylim
        ax.set_ylim(lo, hi)
        step = tick_step(lo, hi)
        ax.yaxis.set_major_locator(MultipleLocator(step))
        ax.yaxis.set_minor_locator(MultipleLocator(step / 5 if step % 5 == 0 else step / 2))
        ax.grid(axis="y", color="0.85", lw=0.5)
        ax.set_title(names[m] + "\n" + bl, fontsize=7, loc="left")
    for ax in list(axes.flat)[len(cases):]:
        ax.axis("off")
    for ax in axes[:, 0]:
        ax.set_ylabel(ylabel)
    for ax in axes[-1, :]:
        ax.set_xlabel("RI_AO_RATIO")
    list(axes.flat)[-1].legend(*axes.flat[0].get_legend_handles_labels(), loc="center", frameon=True, fancybox=False,
                               edgecolor="black", facecolor="white", framealpha=1)
    fig.tight_layout()
    fig.savefig(fname, dpi=200)


# N_RI used in % of the requested NINT(RI_AO_RATIO * N_AO)
panels("n_ri_used.png", 6, "used / requested (%)",
       lambda v, c, r: 100.0 * v / float(c[r][4]), ylim=(40, 110))
# G0W0 band gap in meV relative to the PR value at RI_AO_RATIO 3 of the same case
panels("gw_gaps.png", 7, r"$E_\mathrm{gap} - E_\mathrm{gap}^\mathrm{PR,3}$ (meV)",
       lambda v, c, r: 1000.0 * (v - float(c["p3"][7])))
