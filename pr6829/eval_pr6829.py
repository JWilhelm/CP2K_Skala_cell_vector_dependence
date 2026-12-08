# Check of cp2k/cp2k PR 6829 against issue 6758: cell-vector test, rotation, shear, pressure vs -dE/dV, NaCl E(V) scan.
# usage: cd pr6829 && python3 eval_pr6829.py > eval_pr6829.txt   ("base" = the CP2K master commit de3565890a the PR sits on, "pr" = PR head 10a4eccfd5)
import os
import re
HA_MEV = 27211.386245988
BAR = 4.3597447222071e-18 / (0.529177210903e-10) ** 3 * 1e-5
def read(d):
    if not os.path.exists(f"{d}/run.out"):
        return None
    t = open(f"{d}/run.out").read()
    m = re.findall(r"ENERGY\| Total FORCE_EVAL \( QS \) energy \[hartree\]\s+(\S+)", t)
    if not m or "PROGRAM ENDED" not in t:
        return None
    v = float(re.search(r"CELL\| Volume \[angstrom\^3\]:\s+(\S+)", t).group(1)) / 0.529177210903**3
    s = None
    if "STRESS| Analytical stress tensor [bar]" in t:
        blk = t.split("STRESS| Analytical stress tensor [bar]")[-1].splitlines()[2:5]
        s = [[float(x) for x in l.split()[2:5]] for l in blk]
    return float(m[-1]), v, s, "SCF run NOT converged" not in t
def six(s):
    return "".join(f"{s[i][j]:10.1f}" for i, j in ((0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)))
print("Cell vectors (a1+a2,a2,a3) vs (a1,a2,a3); dE meV/atom; stress xx yy zz xy xz yz in bar")
for b, xs in (("base", ["Si", "NaCl"]), ("pr", ["Si", "C", "SiC", "BN", "BP", "AlP", "NaCl", "LiF", "MgO", "NaF"]), ("cut1200", ["MgO", "BP"])):
    for x in xs:
        top = f"cut1200/pr/{x}" if b == "cut1200" else f"cell/{b}/{x}"
        r0, r1 = read(f"{top}/a1,a2,a3"), read(f"{top}/a1+a2,a2,a3")
        if r0 is None or r1 is None:
            print(b, x, "MISSING"); continue
        dmax = max(abs(r1[2][i][j] - r0[2][i][j]) for i in range(3) for j in range(3))
        print(f"{b:7s} {x:4s} dE {(r1[0]-r0[0])*HA_MEV/2:9.4f}  max|dsigma| {dmax:7.1f}  conv {r0[3] and r1[3]}")
        print("     (a1,a2,a3)   " + six(r0[2])); print("     (a1+a2,a2,a3)" + six(r1[2]))
print("Rotation by 15 deg about z (pr): E(z15) - E(z0) in meV/atom")
for x in ("Si", "C"):
    r0, r1 = read(f"rot/pr/{x}/z0"), read(f"rot/pr/{x}/z15")
    print(x, "MISSING" if None in (r0, r1) else f"{(r1[0]-r0[0])*HA_MEV/2:9.4f}  conv {r0[3] and r1[3]}")
print("Shear +-0.002 (pr): sigma_xy from energies vs printed at (a1,a2,a3), bar")
for x in ("Si", "C"):
    rp, rm, r0 = read(f"shear/pr/{x}/xy+0.0020"), read(f"shear/pr/{x}/xy-0.0020"), read(f"cell/pr/{x}/a1,a2,a3")
    if None in (rp, rm, r0):
        print(x, "MISSING"); continue
    # E(eps) with symmetric shear eps_xy = eps_yx = eps: dE/deps = 2 V sigma_xy; CP2K prints the stress with sign convention sigma = -(1/V) dE/deps
    print(x, f"FD {(rp[0]-rm[0])/0.004/2/r0[1]*BAR:9.1f} (sign as dE/deps)  printed {r0[2][0][1]:9.1f}")
print("Pressure (pr): -dE/dV (a +- 0.1 %) vs printed trace/3 at a_exp; atom grid r240/l590")
for x in ("NaCl", "C"):
    rp, rm, r0, rf = read(f"pcheck/pr/{x}/s+0.001"), read(f"pcheck/pr/{x}/s-0.001"), read(f"cell/pr/{x}/a1,a2,a3"), read(f"pcheck/pr/{x}/r240l590")
    if None in (rp, rm, r0):
        print(x, "MISSING"); continue
    p0 = sum(r0[2][i][i] for i in range(3)) / 3
    fine = "fine grid MISSING" if rf is None else f"fine grid: E-E(r160) {(rf[0]-r0[0])*HA_MEV/2:8.3f} p {sum(rf[2][i][i] for i in range(3))/3:9.1f} offdiag {rf[2][0][1]:7.1f}"
    print(f"{x:4s} p_FD {-(rp[0]-rm[0])/(rp[1]-rm[1])*BAR:9.1f}  printed {p0:9.1f} | {fine}")
for b in ("base", "pr"):
    print(f"NaCl E(V) scan ({b}): s [%], E-E(0) [meV/atom], printed p [bar], -dE/dV to next point [bar]")
    pts = {0.0: f"cell/{b}/NaCl/a1,a2,a3", 0.001: f"pcheck/{b}/NaCl/s+0.001", -0.001: f"pcheck/{b}/NaCl/s-0.001"}
    for s in ("0.0005", "0.0015", "0.0020"):
        for sign in "+-":
            pts[float(sign + s)] = f"escan/{b}/NaCl/s{sign}{s}"
    data = {s: read(d) for s, d in sorted(pts.items())}
    if None in data.values():
        print("MISSING", [s for s, r in data.items() if r is None]); continue
    ss = sorted(data); e0 = data[0.0][0]
    for i, s in enumerate(ss):
        e, v, st, _ = data[s]
        fd = f"{-(data[ss[i+1]][0]-e)/(data[ss[i+1]][1]-v)*BAR:10.1f}" if i + 1 < len(ss) else ""
        print(f"   {100*s:6.2f} {(e-e0)*HA_MEV/2:9.4f} {sum(st[k][k] for k in range(3))/3:10.1f} {fd:>10s}  E = {e:.8f} Ha")
