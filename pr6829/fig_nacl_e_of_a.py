import re, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
t = open(sys.argv[1]).read()
def scan(b):
    blk = t.split(f"NaCl E(V) scan ({b})")[1].splitlines()[1:10]
    return [float(l.split()[0]) * 100 for l in blk], [float(l.split()[1]) for l in blk]
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 11, "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})
fig, ax = plt.subplots(figsize=(5.2, 3.6))
x, y = scan("base"); ax.plot(x, y, "o-", color="tab:blue", label="current CP2K master")
x, y = scan("pr"); ax.plot(x, y, "s-", color="tab:red", label="with PR 6829")
ax.set_xlabel(r"Change of the lattice constant $(a - a_\mathrm{exp})/a_\mathrm{exp}$ ($10^{-4}$)")
ax.set_ylabel(r"$E(a) - E(a_\mathrm{exp})$ (meV/atom)")
ax.xaxis.set_major_locator(MultipleLocator(10)); ax.xaxis.set_minor_locator(MultipleLocator(5))
ax.yaxis.set_major_locator(MultipleLocator(20)); ax.yaxis.set_minor_locator(MultipleLocator(10))
ax.set_ylim(-30, 70); ax.grid(alpha=0.3)
ax.legend(loc="upper center", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
ax.set_title("NaCl, Skala, Monkhorst-Pack 9x9x9", fontsize=11)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=200)
