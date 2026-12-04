# Table of all test cases of PR cp2k/cp2k#6775 from cases/<case>/{m3..p5}/output.out:
# m3/m4/m5 = current CP2K master 5df860e2df, p3/p4/p5 = PR, RI_AO_RATIO 3/4/5. requested = NINT(ratio*N_AO).
import re, glob, os
def get(f):
    if not os.path.exists(f): return None
    t = open(f, errors="replace").read()
    def last(p):
        m = re.findall(p, t); return m[-1] if m else "-"
    return dict(nao=last(r"Number of orbital functions:\s+(\d+)"),
                pool=last(r"Functions in the reference RI pool:\s+(\d+)"),
                nri=last(r"RI functions for χ, ε, W:\s+(\d+)"),
                gi=last(r"\n G0W0 indirect band gap \(eV\):\s+(\S+)"),
                gd=last(r"\n G0W0 direct band gap \(eV\):\s+(\S+)"),
                t=last(r"\n CP2K\s+1\s+1\.0\s+\S+\s+\S+\s+\S+\s+(\S+)"),
                err="ABORT" if "ABORT" in t else ("WARN_RI" if "fewer" in t and "RI_AO_RATIO" in t else ""))
print("case run nodes n_ao requested pool used gap_ind_eV gap_dir_eV wall_s core_h note")
for d in sorted(glob.glob("cases/*/")):
    case = os.path.basename(d.rstrip("/"))
    nodes = int(re.search(r"--nodes=(\d+)", open(d + "run.sbatch").read()).group(1))
    for run, f in [(r, f"{d}{r}/output.out") for r in ("m3", "p3", "m4", "p4", "m5", "p5")]:
        v = get(f)
        if v is None: continue
        ratio = int(run[1])
        req = str(round(ratio * int(v["nao"]))) if v["nao"] != "-" else "-"
        ch = "%.1f" % (float(v["t"]) * nodes * 128 / 3600) if v["t"] != "-" else "-"
        print(case, run, nodes, v["nao"], req, v["pool"], v["nri"], v["gi"], v["gd"], v["t"], ch, v["err"] or "-")
