# Sensitivity profile: |change in AB retained| per cycle between neighbouring timings.
# XCal drawn above the axis, snapshot mirrored below. Solid = paired 95% CI of the slope excludes 0.
# Baseline-free: each rule is compared only with itself.
# Usage: sens_profile.py <results dir> <out svg> [stat]
import csv, math, os, sys
R, OUT = sys.argv[1], sys.argv[2]; ST = sys.argv[3] if len(sys.argv) > 3 else "TstABMem"
INK, MUTED, GRID, BG = "#1f1f1d", "#5f5e5a", "#e4e2dd", "#fcfcfb"
CX, CS = "#1b8fb0", "#e46f6f"
d = {}
for r in csv.DictReader(open(os.path.join(R, "snapcyc", "snap_runs.csv"))):
    if r["minusQ1"] == r["minusM"]:
        d.setdefault(("snap", r["theta"]), {}).setdefault(int(r["minusQ1"]), {})[int(r["run"])] = float(r[ST])
for r in csv.DictReader(open(os.path.join(R, "xcal", "mtau", "mtau_runs.csv"))):
    mt = float(r["mtau"])
    if r["theta"] in ("disc", "both") and 98 - mt >= -1:
        d.setdefault(("xcal", r["theta"]), {}).setdefault(max(0, 98 - round(mt)), {})[int(r["run"])] = float(r[ST])

def profile(cur):
    xs = sorted(cur); out = []
    for a, b in zip(xs, xs[1:]):
        v = [(cur[b][i] - cur[a][i]) / (b - a) for i in sorted(cur[a])]
        n = len(v); m = sum(v) / n; se = math.sqrt(sum((x - m) ** 2 for x in v) / (n - 1) / n)
        out.append((a, b, m, abs(m) - 1.984 * se > 0))
    return out

PANELS = [("both", "Both gates continuous"), ("disc", "Both gates discrete")]
W, ML, PW, PH, TOP, GAP = 980, 90, 640, 150, 140, 80   # PH = half-height (each side)
H = TOP + len(PANELS) * (2 * PH + GAP) + 10
YM = 0.1
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{BG}"/>',
       f'<text x="20" y="32" font-size="19" font-weight="600" fill="{INK}">Where AB retention is sensitive to timing: XCal pockets are shallower</text>',
       f'<text x="20" y="54" font-size="12.5" fill="{MUTED}">Bar height = |change in AB retained| per cycle between neighbouring timings (mean of 100 paired seeds).</text>',
       f'<text x="20" y="72" font-size="12.5" fill="{MUTED}">Solid = change is real (paired 95% CI excludes 0); pale = not distinguishable from 0.</text>',
       f'<text x="20" y="90" font-size="12.5" fill="{MUTED}">Each rule is compared only with itself (no baseline). XCal at its paired snapshot cycle, 98 − MTau.</text>']
summary = []
for pi, (th, name) in enumerate(PANELS):
    oy = TOP + pi * (2 * PH + GAP); zy = oy + PH
    sx = lambda c: ML + c / 99 * PW
    svg.append(f'<text x="{ML}" y="{oy-12}" font-size="15" font-weight="700" fill="{INK}">{name}</text>')
    for k in range(-4, 5):
        v = k * 0.025; y = zy - v / YM * PH
        svg.append(f'<line x1="{ML}" y1="{y:.1f}" x2="{ML+PW}" y2="{y:.1f}" stroke="{GRID}"/>')
        if k % 2 == 0:
            svg.append(f'<text x="{ML-8}" y="{y+4:.1f}" font-size="11" text-anchor="end" fill="{MUTED}">{abs(v):.2f}</text>')
    for c in [0, 25, 50, 75, 99]:
        svg.append(f'<line x1="{sx(c):.1f}" y1="{oy}" x2="{sx(c):.1f}" y2="{oy+2*PH}" stroke="{GRID}"/>')
        svg.append(f'<text x="{sx(c):.1f}" y="{oy+2*PH+16}" font-size="11" text-anchor="middle" fill="{INK}">{c}</text>')
    svg.append(f'<text x="{ML+PW/2}" y="{oy+2*PH+36}" font-size="12" text-anchor="middle" fill="{MUTED}">minus-phase timing (cycle in trial)</text>')
    svg.append(f'<text transform="translate({ML-48},{zy}) rotate(-90)" font-size="11.5" text-anchor="middle" fill="{MUTED}">|Δ AB retained| per cycle</text>')
    for rule, c, sign, lab in [("xcal", CX, 1, "XCal"), ("snap", CS, -1, "Snapshot")]:
        prof = profile(d[(rule, th)])
        for a, b, m, sig in prof:
            h = min(abs(m), YM) / YM * PH
            y = zy - h if sign > 0 else zy
            svg.append(f'<rect x="{sx(a)+0.5:.1f}" y="{y:.1f}" width="{sx(b)-sx(a)-1:.1f}" height="{h:.1f}" fill="{c}" fill-opacity="{0.9 if sig else 0.22}"><title>{lab} {a}-{b}: {m:+.4f} per cycle</title></rect>')
        span = sum(b - a for a, b, m, s in prof if s); peak = max(abs(m) for a, b, m, s in prof if s)
        area = sum((b - a) * abs(m) for a, b, m, s in prof if s)
        summary.append((name, lab, span, peak, area))
        ty = oy + 20 if sign > 0 else oy + 2 * PH - 34
        svg.append(f'<text x="{ML+PW+20}" y="{ty}" font-size="14" font-weight="700" fill="{c}">{lab} {"▲" if sign > 0 else "▼"}</text>')
        svg.append(f'<text x="{ML+PW+20}" y="{ty+19}" font-size="12.5" fill="{INK}">steepest: {peak:.3f} per cycle</text>')
    svg.append(f'<line x1="{ML}" y1="{zy}" x2="{ML+PW}" y2="{zy}" stroke="{INK}" stroke-width="1"/>')
svg.append("</svg>")
open(OUT, "w", encoding="utf-8").write("\n".join(svg))
print("wrote", OUT, W, H)
for s in summary: print(f"{s[0]:22s} {s[1]:9s} span {s[2]:3d}  peak {s[3]:.3f}  total sig change {s[4]:.3f}")
