# 2x2 spread: XCal MTau sweep (left) vs snapshot-cycle sweep (right);
# rows: AB retained after AC, epochs to learn AB. Both columns share the x axis
# (minus-phase time in the trial, cycle 0-99): XCal points sit at AvgM's mean lag
# (cycle 99 - MTau), snapshot points at the cycle where ActQ1 and ActM are both taken.
# n = 100 runs per point (seeds 1-100), mean +/- 95% CI (t, df 99).
# Usage: sweep_2x2.py <results dir> <out svg>
import csv, math, os, sys

R, OUT = sys.argv[1], sys.argv[2]
STATS = ["TstABMem", "firstPerfect"]
THETAS = ["disc", "both"]
NAME = {"disc": "Both gates discrete", "both": "Both gates continuous"}
COL = {"disc": "#2a78d6", "both": "#eda100"}
INK, MUTED, GRID, BG = "#1f1f1d", "#5f5e5a", "#e4e2dd", "#fcfcfb"


def rd(*p):
    return csv.DictReader(open(os.path.join(R, *p)))


def add(d, key, r):
    d.setdefault(key, {})[int(r["run"])] = {s: float(r[s]) for s in STATS}


snap, xcal, orig, omitted = {}, {}, {}, set()
for r in rd("snapcyc", "snap_runs.csv"):
    if r["minusQ1"] == r["minusM"]:
        add(snap, (int(r["minusQ1"]), r["theta"]), r)
for r in rd("xcal", "mtau", "mtau_runs.csv"):
    if r["theta"] in THETAS:
        mt = float(r["mtau"])
        if 99 - mt < 0:
            omitted.add(mt)
        else:
            add(xcal, (mt, r["theta"]), r)
for fn, c, t in [("sweep_runs.csv", "discrete", "disc"), ("grid_runs.csv", "CA1_k0.00_DG_k0.00", "both")]:
    for r in rd("n100", fn):
        if r["cond"] == c:
            add(orig, t, r)


def msem(d, s):
    v = [x[s] for x in d.values()]
    n = len(v); m = sum(v) / n
    assert n == 100, n
    return m, 1.984 * math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)


def marker(th, x, y, hollow, tip="", r=6):
    c = COL[th]
    a = f'fill="{BG if hollow else c}" stroke="{c}" stroke-width="2.4"'
    if th == "disc":
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" {a}><title>{tip}</title></circle>'
    q = r * 1.2
    return f'<polygon points="{x:.1f},{y-q:.1f} {x+q:.1f},{y+q*0.8:.1f} {x-q:.1f},{y+q*0.8:.1f}" {a}><title>{tip}</title></polygon>'


def text(x, y, s, size=14, weight="400", anchor="start", fill=INK):
    w = f' font-weight="{weight}"' if weight != "400" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{w} text-anchor="{anchor}" fill="{fill}">{s}</text>'


ROWS = [("TstABMem", "AB retained after AC", "proportion of AB recalled", 1.0, 0.2, "{:.1f}"),
        ("firstPerfect", "Epochs to learn AB", "epoch (10 = never learned)", 12, 2, "{:.0f}")]
COLS = [("xcal", "XCal sweep", "AvgM time constant MTau; point at AvgM's mean lag (cycle 99 − MTau)"),
        ("snap", "Snapshot sweep", "ActQ1 and ActM both taken at cycle x")]
PW, PH = 620, 330
ML, CG = 100, 130            # left margin, gap between columns
TOP, RG = 200, 125           # top of first panel, gap between rows
W = ML + 2 * PW + CG + 40
H = TOP + 2 * PH + RG + 110

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{BG}"/>']

# legend (shared)
ly = 30
for ti, th in enumerate(THETAS):
    y = ly + 26 * ti
    x = ML
    svg.append(f'<line x1="{x}" y1="{y}" x2="{x+34}" y2="{y}" stroke="{COL[th]}" stroke-width="3"/>' + marker(th, x + 17, y, False))
    svg.append(text(x + 44, y + 5, NAME[th], 15, "600"))
    x += 280
    svg.append(f'<rect x="{x}" y="{y-6}" width="34" height="12" fill="{COL[th]}" fill-opacity="0.18"/>')
    svg.append(f'<line x1="{x}" y1="{y}" x2="{x+34}" y2="{y}" stroke="{COL[th]}" stroke-width="2" stroke-dasharray="6 4"/>')
    svg.append(text(x + 44, y + 5, f"original snapshot rule (ActQ1 at 25, ActM at 75), {NAME[th].split()[-1]}, ± 95% CI", 14))
svg.append(text(ML, ly + 64, "n = 100 runs per point (seeds 1–100), mean ± 95% CI. Filled markers: XCal; hollow markers: snapshot.", 13.5, fill=MUTED))

for ci, (rule, ctitle, csub) in enumerate(COLS):
    ox = ML + ci * (PW + CG)
    svg.append(text(ox, TOP - 66, ctitle, 21, "700"))
    svg.append(text(ox, TOP - 44, csub, 13.5, fill=MUTED))
    for ri, (st, ptitle, ylab, y1, step, fmt) in enumerate(ROWS):
        oy = TOP + ri * (PH + RG)
        sx = lambda c: ox + c / 99 * PW
        sy = lambda v: oy + PH - v / y1 * PH
        if ri > 0:
            pass
        svg.append(text(ox, oy - 10, ptitle, 16, "600"))
        for k in range(round(y1 / step) + 1):
            v = k * step
            svg.append(f'<line x1="{ox}" y1="{sy(v):.1f}" x2="{ox+PW}" y2="{sy(v):.1f}" stroke="{GRID}"/>')
            svg.append(text(ox - 10, sy(v) + 5, fmt.format(v), 14, anchor="end"))
        for c in [0, 25, 50, 75, 99]:
            svg.append(f'<line x1="{sx(c):.1f}" y1="{oy}" x2="{sx(c):.1f}" y2="{oy+PH}" stroke="{GRID}"/>')
            svg.append(text(sx(c), oy + PH + 20, c, 14, anchor="middle"))
        svg.append(text(ox - 10, oy + PH + 20, "cycle", 12.5, anchor="end", fill=MUTED))
        if rule == "xcal":
            for mt in sorted({k[0] for k in xcal}):
                svg.append(text(sx(99 - mt), oy + PH + 40, f"{mt:g}", 12.5, anchor="middle", fill=MUTED))
            svg.append(text(ox - 10, oy + PH + 40, "MTau", 12.5, anchor="end", fill=MUTED))
        svg.append(text(ox + PW / 2, oy + PH + (62 if rule == "xcal" else 44), "minus-phase time in trial (earlier ← → later)", 13.5, anchor="middle", fill=MUTED))
        svg.append(f'<text transform="translate({ox-52},{oy+PH/2}) rotate(-90)" font-size="14" text-anchor="middle" fill="{MUTED}">{ylab}</text>')
        for th in THETAS:
            m, se = msem(orig[th], st)
            svg.append(f'<rect x="{ox}" y="{sy(m+se):.1f}" width="{PW}" height="{sy(m-se)-sy(m+se):.1f}" fill="{COL[th]}" fill-opacity="0.16"><title>{NAME[th]}, original 25/75: {m:.3f} ± {se:.3f}</title></rect>')
            svg.append(f'<line x1="{ox}" y1="{sy(m):.1f}" x2="{ox+PW}" y2="{sy(m):.1f}" stroke="{COL[th]}" stroke-width="2" stroke-dasharray="6 4"/>')
        for th in THETAS:
            if rule == "snap":
                pts = [(q, msem(d, st), f"snapshot at cycle {q}") for (q, t), d in snap.items() if t == th]
            else:
                pts = [(99 - mt, msem(d, st), f"XCal MTau {mt:g}") for (mt, t), d in xcal.items() if t == th]
            pts.sort(key=lambda p: p[0])
            svg.append(f'<polyline fill="none" stroke="{COL[th]}" stroke-width="3" points="' + " ".join(f"{sx(c):.1f},{sy(m):.1f}" for c, (m, _), _ in pts) + '"/>')
            for c, (m, se), tip in pts:
                ex, ea, eb = sx(c), sy(m - se), sy(m + se)
                svg.append(f'<path d="M{ex:.1f},{ea:.1f}V{eb:.1f}M{ex-5:.1f},{ea:.1f}H{ex+5:.1f}M{ex-5:.1f},{eb:.1f}H{ex+5:.1f}" stroke="{INK}" stroke-width="1.6" fill="none"/>')
                svg.append(marker(th, sx(c), sy(m), rule == "snap", f"{NAME[th]}, {tip}: {m:.3f} ± {se:.3f}"))

OM = ", ".join(f"{m:g}" for m in sorted(omitted))
svg.append(text(ML, H - 14, f"XCal MTau {OM} are centred before the trial starts and are not shown. Snapshot cycle c and MTau 99 − c are matched to within one cycle.", 13.5, fill=MUTED))
svg.append("</svg>")
open(OUT, "w", encoding="utf-8").write("\n".join(svg))
print(OUT, W, H)
