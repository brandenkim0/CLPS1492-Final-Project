# Two-part figure. A: discrete − continuous AB retention (paired by seed), one line per rule, no cutoff shading.
# B: mean |theta effect| over minus-phase timings (x < 75), bootstrap 95% CI over seeds (paired across points and rules).
# x = minus-phase time in trial: snapshot at ActQ1 = ActM = cycle x, XCal at 99 − MTau.
# Mean ± 95% CI of the paired differences, n = 100. Usage: diff_plot.py <results dir> <out svg>
import csv, math, os, random, sys

R, OUT = sys.argv[1], sys.argv[2]
INK, MUTED, GRID, BG = "#1f1f1d", "#5f5e5a", "#e4e2dd", "#fcfcfb"
CX, CS = "#1b8fb0", "#e46f6f"   # XCal, snapshot (same as the split figure)
ST = "TstABMem"


def rd(*p):
    return csv.DictReader(open(os.path.join(R, *p)))


snap, xcal, orig, omitted = {}, {}, {}, set()
for r in rd("snapcyc", "snap_runs.csv"):
    if r["minusQ1"] == r["minusM"]:
        snap.setdefault((int(r["minusQ1"]), r["theta"]), {})[int(r["run"])] = float(r[ST])
for r in rd("xcal", "mtau", "mtau_runs.csv"):
    if r["theta"] in ("disc", "both"):
        mt = float(r["mtau"])
        if 99 - mt < 0:
            omitted.add(mt)
        else:
            xcal.setdefault((mt, r["theta"]), {})[int(r["run"])] = float(r[ST])
for fn, c, t in [("sweep_runs.csv", "discrete", "disc"), ("grid_runs.csv", "CA1_k0.00_DG_k0.00", "both")]:
    for r in rd("n100", fn):
        if r["cond"] == c:
            orig.setdefault(t, {})[int(r["run"])] = float(r[ST])


def pd(a, b):
    runs = sorted(a)
    assert runs == sorted(b) and len(runs) == 100
    d = [a[i] - b[i] for i in runs]
    n = len(d); m = sum(d) / n
    se = math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1) / n)
    return m, se


series = {
    "snap": sorted((q, pd(snap[(q, "disc")], snap[(q, "both")])) for (q, t) in snap if t == "disc"),
    "xcal": sorted((99 - mt, pd(xcal[(mt, "disc")], xcal[(mt, "both")]), mt) for (mt, t) in xcal if t == "disc"),
}
om, ose = pd(orig["disc"], orig["both"])
lo = min(min(m - s for _, (m, s), *_ in v) for v in series.values())
hi = max(max(m + s for _, (m, s), *_ in v) for v in series.values())
Y0, Y1, STEP = -0.2, 0.3, 0.1   # clipped: points below Y0 are marked at the edge with their value
assert hi <= Y1, hi

W, PW, PH, ML, TOP = 1180, 640, 300, 85, 150
H = TOP + PH + 95
sx = lambda c: ML + c / 99 * PW
sy = lambda v: TOP + PH - (v - Y0) / (Y1 - Y0) * PH
OM = ", ".join(f"{m:g}" for m in sorted(omitted))
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{BG}"/>',
       f'<text x="20" y="30" font-size="19" font-weight="600" fill="{INK}">Theta effect on AB retention: discrete − continuous</text>',
       f'<text x="{ML}" y="{TOP-12}" font-size="15" font-weight="600" fill="{INK}">A. Theta effect at each timing</text>',
       f'<text x="20" y="51" font-size="12.5" fill="{MUTED}">Paired by seed, n = 100 per point, mean ± 95% CI. Above 0 = discrete retains more AB. Axis clipped at −0.2.</text>',
       f'<text x="20" y="69" font-size="12.5" fill="{MUTED}">Snapshot: ActQ1 = ActM = cycle x. XCal at cycle 99 − MTau (MTau {OM} not shown). Original rule (25/75): {om:+.3f} ± {1.984*ose:.3f} (95% CI).</text>']
lx, ly = 20, 100
for name, c, hollow in [("XCal (AvgM)", CX, False), ("Snapshot", CS, True)]:
    svg.append(f'<line x1="{lx}" y1="{ly}" x2="{lx+28}" y2="{ly}" stroke="{c}" stroke-width="2"/>'
               f'<circle cx="{lx+14}" cy="{ly}" r="4" fill="{BG if hollow else c}" stroke="{c}" stroke-width="2"/>')
    svg.append(f'<text x="{lx+36}" y="{ly+4}" font-size="12.5" fill="{INK}">{name}</text>')
    lx += 160
k = 0
while Y0 + k * STEP <= Y1 + 1e-9:
    v = round(Y0 + k * STEP, 6)
    svg.append(f'<line x1="{ML}" y1="{sy(v):.1f}" x2="{ML+PW}" y2="{sy(v):.1f}" stroke="{GRID}"/>')
    svg.append(f'<text x="{ML-8}" y="{sy(v)+4:.1f}" font-size="11" text-anchor="end" fill="{MUTED}">{v:+.1f}</text>' if v else
               f'<text x="{ML-8}" y="{sy(v)+4:.1f}" font-size="11" text-anchor="end" fill="{MUTED}">0</text>')
    k += 1
svg.append(f'<rect x="{sx(75):.1f}" y="{TOP}" width="{sx(99)-sx(75):.1f}" height="{PH}" fill="#8a8984" fill-opacity="0.13"/>')
svg.append(f'<text x="{sx(87):.1f}" y="{TOP+16}" font-size="11" font-weight="600" text-anchor="middle" fill="{MUTED}">Plus phase (discrete theta)</text>')
svg.append(f'<text x="{sx(87):.1f}" y="{TOP+30}" font-size="10.5" text-anchor="middle" fill="{MUTED}">minus snapshot / AvgM centre</text>')
svg.append(f'<text x="{sx(87):.1f}" y="{TOP+43}" font-size="10.5" text-anchor="middle" fill="{MUTED}">falls after the guess</text>')
svg.append(f'<clipPath id="plot"><rect x="{ML}" y="{TOP}" width="{PW}" height="{PH}"/></clipPath>')
for c in [0, 25, 50, 75, 99]:
    svg.append(f'<line x1="{sx(c):.1f}" y1="{TOP}" x2="{sx(c):.1f}" y2="{TOP+PH}" stroke="{GRID}"/>')
    svg.append(f'<text x="{sx(c):.1f}" y="{TOP+PH+16}" font-size="11" text-anchor="middle" fill="{INK}">{c}</text>')
for x, _, mt in series["xcal"]:
    svg.append(f'<text x="{sx(x):.1f}" y="{TOP+PH+33}" font-size="10" text-anchor="middle" fill="{MUTED}">{mt:g}</text>')
svg.append(f'<text x="{ML-8}" y="{TOP+PH+16}" font-size="10" text-anchor="end" fill="{MUTED}">cycle</text>')
svg.append(f'<text x="{ML-8}" y="{TOP+PH+33}" font-size="10" text-anchor="end" fill="{MUTED}">MTau</text>')
svg.append(f'<text x="{ML+PW/2}" y="{TOP+PH+55}" font-size="12" text-anchor="middle" fill="{MUTED}">minus-phase time in trial (earlier ← → later)</text>')
svg.append(f'<text transform="translate({ML-50},{TOP+PH/2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">AB retained, discrete − continuous</text>')
svg.append(f'<line x1="{ML}" y1="{sy(0):.1f}" x2="{ML+PW}" y2="{sy(0):.1f}" stroke="{INK}" stroke-width="1.3"/>')
for rule, c in [("snap", CS), ("xcal", CX)]:
    pts = series[rule]
    svg.append(f'<polyline clip-path="url(#plot)" fill="none" stroke="{c}" stroke-width="2" points="' + " ".join(f"{sx(p[0]):.1f},{sy(p[1][0]):.1f}" for p in pts) + '"/>')
    for p in pts:
        x, (m, se) = p[0], p[1]
        lab = f"snapshot at cycle {x}" if rule == "snap" else f"XCal MTau {p[2]:g} (cycle {x:g})"
        tip = f"{lab}: discrete − continuous {m:+.3f} ± {1.984*se:.3f} (95% CI)"
        if m < Y0:  # off the bottom: arrow at the edge, labelled with the value
            ex, ey = sx(x), sy(Y0)
            svg.append(f'<path d="M{ex-6:.1f},{ey-14:.1f}H{ex+6:.1f}L{ex:.1f},{ey-3:.1f}Z" fill="{BG if rule == "snap" else c}" stroke="{c}" stroke-width="2"><title>{tip} (off scale)</title></path>')
            svg.append(f'<text x="{ex:.1f}" y="{ey-19:.1f}" font-size="11" font-weight="600" text-anchor="middle" fill="{INK}">{m:+.2f}</text>')
            continue
        svg.append(f'<circle cx="{sx(x):.1f}" cy="{sy(m):.1f}" r="3.4" fill="{BG if rule == "snap" else c}" stroke="{c}" stroke-width="2"><title>{tip}</title></circle>')
        ci = 1.984 * se
        ex, ea, eb = sx(x), sy(max(m - ci, Y0)), sy(min(m + ci, Y1))
        svg.append(f'<path d="M{ex:.1f},{ea:.1f}V{eb:.1f}M{ex-4:.1f},{ea:.1f}H{ex+4:.1f}M{ex-4:.1f},{eb:.1f}H{ex+4:.1f}" stroke="{INK}" stroke-width="1.2" fill="none"><title>{tip}</title></path>')
# ---- B: mean |theta effect| over minus-phase timings ----
MAXX = 75
raw = {"snap": [(q, snap[(q, "disc")], snap[(q, "both")]) for (q, t) in snap if t == "disc" and q < MAXX],
       "xcal": [(99 - mt, xcal[(mt, "disc")], xcal[(mt, "both")]) for (mt, t) in xcal if t == "disc" and 99 - mt < MAXX]}
RUNS = sorted(orig["disc"])


def meanabs(rule, idx):
    tot = 0
    for _, a, b in raw[rule]:
        tot += abs(sum(a[i] - b[i] for i in idx) / len(idx))
    return tot / len(raw[rule])


random.seed(0); NB = 5000
boots = [[random.choice(RUNS) for _ in RUNS] for _ in range(NB)]
est = {r: meanabs(r, RUNS) for r in raw}
bs = {r: [meanabs(r, b) for b in boots] for r in raw}
q = lambda v: (sorted(v)[int(.025 * NB)], sorted(v)[int(.975 * NB) - 1])
dlo, dhi = q([x - y for x, y in zip(bs["xcal"], bs["snap"])])
bx, bw, Y1B = 860, 250, 0.12
gy0, gy1 = TOP + 45, TOP + PH
bys = lambda v: gy1 - v / Y1B * (gy1 - gy0)
svg.append(f'<text x="{bx-60}" y="{TOP-12}" font-size="15" font-weight="600" fill="{INK}">B. Average theta effect</text>')
svg.append(f'<text x="{bx-60}" y="{TOP+6}" font-size="11.5" fill="{MUTED}">mean |discrete − continuous| over timings before 75</text>')
svg.append(f'<text x="{bx-60}" y="{TOP+21}" font-size="11.5" fill="{MUTED}">(lower = less affected by theta); 95% bootstrap CI over seeds</text>')
for k in range(0, 7):
    v = k * 0.02
    svg.append(f'<line x1="{bx}" y1="{bys(v):.1f}" x2="{bx+bw}" y2="{bys(v):.1f}" stroke="{GRID}"/>')
    svg.append(f'<text x="{bx-8}" y="{bys(v)+4:.1f}" font-size="11" text-anchor="end" fill="{MUTED}">{v:.2f}</text>')
svg.append(f'<line x1="{bx}" y1="{gy1}" x2="{bx+bw}" y2="{gy1}" stroke="{INK}"/>')
svg.append(f'<text transform="translate({bx-48},{(gy0+gy1)/2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">mean |Δ AB retained|</text>')
for k, (rule, name, c, hollow) in enumerate([("xcal", "XCal", CX, False), ("snap", "Snapshot", CS, True)]):
    x = bx + bw * (0.3 + 0.4 * k)
    lo, hi = q(bs[rule])
    svg.append(f'<path d="M{x:.1f},{bys(lo):.1f}V{bys(hi):.1f}M{x-7:.1f},{bys(lo):.1f}H{x+7:.1f}M{x-7:.1f},{bys(hi):.1f}H{x+7:.1f}" stroke="{c}" stroke-width="2.2" fill="none"/>')
    svg.append(f'<circle cx="{x:.1f}" cy="{bys(est[rule]):.1f}" r="6.5" fill="{BG if hollow else c}" stroke="{c}" stroke-width="2.5"/>')
    svg.append(f'<text x="{x+14:.1f}" y="{bys(est[rule])+4:.1f}" font-size="12.5" fill="{INK}">{est[rule]:.3f}</text>')
    svg.append(f'<text x="{x:.1f}" y="{gy1+18}" font-size="13" font-weight="600" text-anchor="middle" fill="{c}">{name}</text>')
    svg.append(f'<text x="{x:.1f}" y="{gy1+34}" font-size="11" text-anchor="middle" fill="{MUTED}">{len(raw[rule])} timings</text>')
d = est["xcal"] - est["snap"]
svg.append(f'<text x="{bx-60}" y="{gy1+62}" font-size="12.5" font-weight="600" fill="{INK}">Paired XCal − snapshot: {d:+.3f} [{dlo:+.3f}, {dhi:+.3f}]</text>')
print("panelB", {r: (round(est[r], 4), q(bs[r])) for r in raw}, "diff", round(d, 4), (dlo, dhi))
svg.append("</svg>")
open(OUT, "w", encoding="utf-8").write("\n".join(svg))
print("wrote", OUT, W, H)
for rule in series:
    print(rule, " ".join(f"{p[0]:g}:{p[1][0]:+.3f}±{p[1][1]:.3f}" for p in series[rule]))
print(f"orig {om:+.3f} ± {ose:.3f}")
