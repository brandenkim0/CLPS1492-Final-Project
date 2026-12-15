# Snapshot vs XCal sweep, split into a 2x2 grid: columns = theta (cosine left,
# discrete right), rows = AB retained (top) and epochs to learn AB (bottom).
# No robustness shading. Colour encodes the rule (light blue = XCal, coral = snapshot); grey = original 25/75 rule.
# x = minus-phase time in trial; XCal points at 99 - MTau. Mean ± 95% CI, n = 100.
# Usage: split_plot.py <results dir> <out svg>
import csv, math, os, sys

R, OUT = sys.argv[1], sys.argv[2]
STATS = ["TstABMem", "firstPerfect"]
COLS = [("both", "Both gates continuous"), ("disc", "Both gates discrete")]
INK, MUTED, GRID, BG = "#1f1f1d", "#5f5e5a", "#e4e2dd", "#fcfcfb"
CX, CS, CB = "#1b8fb0", "#e46f6f", "#77766f"  # XCal (light blue), snapshot (coral), original-rule baseline


def rd(*p):
    return csv.DictReader(open(os.path.join(R, *p)))


def add(d, key, r):
    d.setdefault(key, {})[int(r["run"])] = {s: float(r[s]) for s in STATS}


snap, xcal, orig, omitted = {}, {}, {}, set()
for r in rd("snapcyc", "snap_runs.csv"):
    if r["minusQ1"] == r["minusM"]:
        add(snap, (int(r["minusQ1"]), r["theta"]), r)
for r in rd("xcal", "mtau", "mtau_runs.csv"):
    if r["theta"] in ("disc", "both"):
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
    return m, 1.984 * math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)  # 95% CI half-width (t, df 99)


def better(d, o, s):
    """True if d beats the original rule o on stat s: paired 95% CI (same seeds) excludes 0
    in the better direction (higher retention; fewer epochs to learn AB)."""
    runs = sorted(d)
    assert runs == sorted(o) and len(runs) == 100
    v = [d[i][s] - o[i][s] for i in runs]
    n = len(v); m = sum(v) / n
    se = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)
    lo, hi = m - 1.984 * se, m + 1.984 * se
    return lo > 0 if s == "TstABMem" else hi < 0


def spans(xs, flags, pad=2.5):
    """Contiguous runs of tested points that are better -> [start, end] in cycles."""
    out, cur = [], None
    for x, f in zip(xs, flags):
        if f:
            cur = [x, x] if cur is None else [cur[0], x]
        elif cur is not None:
            out.append(cur); cur = None
    if cur is not None:
        out.append(cur)
    return [(max(0, a - pad), min(99, b + pad)) for a, b in out]


def marker(c, x, y, hollow, tip="", r=3.4):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{BG if hollow else c}" stroke="{c}" stroke-width="2"><title>{tip}</title></circle>'


ROWS = [("TstABMem", "AB retained after AC", "proportion recalled", 1.0, 0.2, "{:.1f}"),
        ("firstPerfect", "Epochs to learn AB", "epoch (10 = never learned)", 12, 2, "{:.0f}")]
OM = ", ".join(f"{m:g}" for m in sorted(omitted))
W, PW, PH, ML, TOP, CGAP, RGAP = 1100, 450, 250, 75, 148, 85, 95
H = TOP + 2 * PH + RGAP + 100
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{BG}"/>',
       f'<text x="20" y="30" font-size="19" font-weight="600" fill="{INK}">Snapshot vs XCal: minus-phase timing (n = 100 runs per point, mean ± 95% CI)</text>',
       f'<text x="20" y="51" font-size="12.5" fill="{MUTED}">Snapshot sweep: ActQ1 and ActM are both taken at cycle x.</text>',
       f'<text x="20" y="69" font-size="12.5" fill="{MUTED}">XCal points sit at AvgM\'s mean lag (cycle 99 − MTau). MTau {OM} are centred before the trial starts, so they are not shown.</text>']
# legend (one row; colour = rule, theta is the column)
lx, ly = 20, 100
items = [("XCal (AvgM)", CX, False), ("Snapshot", CS, True)]
for name, c, hollow in items:
    svg.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{c}" stroke-width="2"/>' + marker(c, lx + 14, ly, hollow, r=4))
    svg.append(f'<text x="{lx+36}" y="{ly+4}" font-size="12.5" fill="{INK}">{name}</text>')
    lx += 160
svg.append(f'<rect x="{lx}" y="{ly-5}" width="28" height="10" fill="{CB}" fill-opacity="0.18"/>')
svg.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{CB}" stroke-width="1.5" stroke-dasharray="5 4"/>')
svg.append(f'<text x="{lx+36}" y="{ly+4}" font-size="12.5" fill="{INK}">Original rule (ActQ1 at 25, ActM at 75) ± 95% CI, same theta as the column</text>')
pass
SPANS = []

for ci, (th, cname) in enumerate(COLS):
    ox = ML + ci * (PW + CGAP)
    svg.append(f'<text x="{ox+PW/2}" y="{TOP-8}" font-size="15" font-weight="700" text-anchor="middle" fill="{INK}">{cname}</text>')
    for ri, (st, ptitle, ylab, y1, step, fmt) in enumerate(ROWS):
        oy = TOP + 30 + ri * (PH + RGAP)
        sx = lambda c: ox + c / 99 * PW
        sy = lambda v: oy + PH - v / y1 * PH
        svg.append(f'<text x="{ox}" y="{oy-10}" font-size="14" font-weight="600" fill="{INK}">{ptitle}</text>')
        for k in range(round(y1 / step) + 1):
            v = k * step
            svg.append(f'<line x1="{ox}" y1="{sy(v):.1f}" x2="{ox+PW}" y2="{sy(v):.1f}" stroke="{GRID}"/>')
            svg.append(f'<text x="{ox-8}" y="{sy(v)+4:.1f}" font-size="11" text-anchor="end" fill="{MUTED}">{fmt.format(v)}</text>')
        for c in [0, 25, 50, 75, 99]:
            svg.append(f'<line x1="{sx(c):.1f}" y1="{oy}" x2="{sx(c):.1f}" y2="{oy+PH}" stroke="{GRID}"/>')
            svg.append(f'<text x="{sx(c):.1f}" y="{oy+PH+16}" font-size="11" text-anchor="middle" fill="{INK}">{c}</text>')
        for mt in sorted({k[0] for k in xcal}):
            svg.append(f'<text x="{sx(99-mt):.1f}" y="{oy+PH+33}" font-size="10" text-anchor="middle" fill="{MUTED}">{mt:g}</text>')
        svg.append(f'<text x="{ox-8}" y="{oy+PH+16}" font-size="10" text-anchor="end" fill="{MUTED}">cycle</text>')
        svg.append(f'<text x="{ox-8}" y="{oy+PH+33}" font-size="10" text-anchor="end" fill="{MUTED}">MTau</text>')
        if ri == 1:
            svg.append(f'<text x="{ox+PW/2}" y="{oy+PH+55}" font-size="12" text-anchor="middle" fill="{MUTED}">minus-phase time in trial (earlier ← → later)</text>')
        svg.append(f'<text transform="translate({ox-42},{oy+PH/2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">{ylab}</text>')
        m, se = msem(orig[th], st)
        tip = f"{cname}, original rule 25/75: {m:.3f} ± {se:.3f} (95% CI)"
        svg.append(f'<rect x="{ox}" y="{sy(m+se):.1f}" width="{PW}" height="{sy(m-se)-sy(m+se):.1f}" fill="{CB}" fill-opacity="0.18"><title>{tip}</title></rect>')
        svg.append(f'<line x1="{ox}" y1="{sy(m):.1f}" x2="{ox+PW}" y2="{sy(m):.1f}" stroke="{CB}" stroke-width="1.5" stroke-dasharray="5 4"><title>{tip}</title></line>')
        for rule, c in [("snap", CS), ("xcal", CX)]:
            if rule == "snap":
                pts = [(q, msem(d, st), f"snapshot at cycle {q}") for (q, t), d in snap.items() if t == th]
            else:
                pts = [(99 - mt, msem(d, st), f"XCal MTau {mt:g} (cycle {99-mt:g})") for (mt, t), d in xcal.items() if t == th]
            pts.sort(key=lambda p: p[0])
            svg.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="' + " ".join(f"{sx(q):.1f},{sy(mm):.1f}" for q, (mm, _), _ in pts) + '"/>')
            for q, (mm, ss), tp in pts:
                t2 = f"{cname}, {tp}: {mm:.3f} ± {ss:.3f}"
                svg.append(marker(c, sx(q), sy(mm), rule == "snap", t2))
                ex, ea, eb = sx(q), sy(mm - ss), sy(mm + ss)
                svg.append(f'<path d="M{ex:.1f},{ea:.1f}V{eb:.1f}M{ex-4:.1f},{ea:.1f}H{ex+4:.1f}M{ex-4:.1f},{eb:.1f}H{ex+4:.1f}" stroke="{INK}" stroke-width="1.2" fill="none"><title>{t2}</title></path>')
svg.append("</svg>")
open(OUT, "w", encoding="utf-8").write("\n".join(svg))
print("wrote", OUT, W, H)
for s in SPANS:
    print(f"{s[0]:20s} {s[1]:22s} {s[2]:9s} {s[3]:5.1f} - {s[4]:5.1f}")
