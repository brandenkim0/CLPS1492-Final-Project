# Learning-rule schematic (fig_error_implementations): A. snapshot rule, B. XCal,
# on the real CA1 trace. Two columns:
#   left  = activity within one trial: what is measured, and when (snapshots / windows)
#   right = the comparison used for learning: the measured values as labelled bars
#           (bar colour = the phase they come from), and each difference as an arrow
#           from the minus value to the plus value, labelled with its sign and size.
# The implementations use the real CA1 unit trace (unit 364, seed 0, trial ab_0, both gates discrete).
# Usage: schematics_combined.py <out dir> <snapshot trace csv> <unit> <xcal trace csv>
import csv, math, sys

OUTDIR, TRACE = sys.argv[1], sys.argv[2]
UNIT = sys.argv[3] if len(sys.argv) > 3 else "364"
# XCal panel: the same unit in the XCal run (XCal on, MTau 75, seed 0, both gates discrete),
# logged by the sim each cycle (xtrace_test.go): act, actLrn, avgSS, avgS, avgM, avgSLrn
XTRACE = sys.argv[4]
xrows = [r for r in csv.DictReader(l for l in open(XTRACE) if not l.startswith("#")) if int(r["cycle"]) >= 0]
xact = [float(r["actLrn"]) for r in xrows]
xS, xM, xSLrn = (float(xrows[-1][k]) for k in ("avgS", "avgM", "avgSLrn"))
INK, MUTED, GRID, BG = "#1f1f1d", "#5f5e5a", "#e4e2dd", "#fcfcfb"
SNAP = "#e46f6f"
Q1BG, MINBG, PLUSBG = "#efede8", "#e3ebf2", "#f6e9dc"          # left-panel phase shading
Q1BAR, MINBAR, PLUSBAR = "#d3cfc5", "#b9c7d3", "#e9c9a8"       # the same phases, as bar fills
AVGS_COL = "#e0602f"
# one colour per measured value, shared by its dot (left) and its bar (right):
# minus side = blue, plus side = orange in every row, ActQ1 = neutral grey
MINUS_COL, PLUS_COL, Q1_COL = "#005196", AVGS_COL, "#8a8273"
MTS = [10, 25, 40, 75, 99]
SHADES = ["#45b3d0", "#2d91bd", "#0070aa", "#005196", "#003583"]

act = [0.0] * 100
for r in csv.DictReader(open(TRACE)):
    if r["unit"] == UNIT:
        act[int(r["cycle"])] = float(r["act"])

# ---- geometry
W = 1150
LX, PW = 70, 560                  # left panel
RX, RW = 750, 240                 # right panel
TX = RX + RW + 14                 # difference labels, right of the right panel
PH = 170                          # panel height (both columns, same activity scale 0..1)
sxL = lambda c: LX + c / 99 * PW


def sy(oy, v):
    return oy + PH - v * PH


def arrow(x1, y1, x2, y2, c=INK, w=1.8):
    ang = math.atan2(y2 - y1, x2 - x1); L = 8
    p1 = (x2 - L * math.cos(ang - 0.45), y2 - L * math.sin(ang - 0.45))
    p2 = (x2 - L * math.cos(ang + 0.45), y2 - L * math.sin(ang + 0.45))
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"/>'
            f'<path d="M{x2:.1f},{y2:.1f}L{p1[0]:.1f},{p1[1]:.1f}L{p2[0]:.1f},{p2[1]:.1f}Z" fill="{c}"/>')


def sgn(v):
    return f"{v:+.2f}".replace("-", "−")


def text(x, y, s, size=12, weight="400", anchor="start", fill=INK):
    w = f' font-weight="{weight}"' if weight != "400" else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}"{w} text-anchor="{anchor}" fill="{fill}">{s}</text>'


def dot(x, y, col, r=6):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke="{BG}" stroke-width="1.5"/>'


def left_panel(oy, phases, trace):
    """Phase shading, axes and an activity trace (list of 100 values)."""
    out = []
    for a0, a1, col, lab in phases:
        out.append(f'<rect x="{sxL(a0):.1f}" y="{oy}" width="{sxL(a1)-sxL(a0):.1f}" height="{PH}" fill="{col}"/>')
        out.append(text((sxL(a0) + sxL(a1)) / 2, oy - 7, lab, 11.5, anchor="middle", fill=MUTED))
    out.append(f'<line x1="{LX}" y1="{oy+PH}" x2="{LX+PW}" y2="{oy+PH}" stroke="{MUTED}"/>')
    out.append(f'<line x1="{LX}" y1="{oy}" x2="{LX}" y2="{oy+PH}" stroke="{MUTED}"/>')
    for c in [0, 25, 50, 75, 99]:
        out.append(text(sxL(c), oy + PH + 16, c, 11, anchor="middle"))
    out.append(text(LX + PW / 2, oy + PH + 34, "cycle within one trial", 12, anchor="middle", fill=MUTED))
    out.append(f'<text transform="translate({LX-16},{oy+PH/2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">CA1 unit activity</text>')
    tr = f'<polyline fill="none" stroke="{INK}" stroke-width="2.2" points="' + " ".join(f"{sxL(t):.1f},{sy(oy, v):.1f}" for t, v in enumerate(trace)) + '"/>'
    return out, tr


def right_axes(oy, n, xlabel=""):
    """Comparison panel axes, activity 0..1 (same scale as the left panel). Returns bar centres."""
    out = []
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        y = sy(oy, v)
        if v > 0:
            out.append(f'<line x1="{RX}" y1="{y:.1f}" x2="{RX+RW}" y2="{y:.1f}" stroke="{GRID}"/>')
        out.append(text(RX - 6, y + 4, f"{v:g}", 11, anchor="end"))
    out.append(f'<line x1="{RX}" y1="{oy}" x2="{RX}" y2="{oy+PH}" stroke="{MUTED}"/>')
    out.append(f'<text transform="translate({RX-36},{oy+PH/2}) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">activity</text>')
    if xlabel:
        out.append(text(RX + RW / 2, oy + PH + 48, xlabel, 12, anchor="middle", fill=MUTED))
    return out, [RX + (i + 0.5) * RW / n for i in range(n)]


def bar(oy, x, v, col, bw, name, sub="", value=True, outline=INK):
    """A labelled bar: name (and sub-label) under the axis, value just above the bar."""
    out = [f'<rect x="{x-bw/2:.1f}" y="{sy(oy, v):.1f}" width="{bw:.1f}" height="{v*PH:.1f}" fill="{col}" stroke="{outline}" stroke-width="1.1"/>']
    out.append(text(x, oy + PH + 16, name, 11.5, "600", anchor="middle"))
    if sub:
        out.append(text(x, oy + PH + 30, sub, 10.5, anchor="middle", fill=MUTED))
    if value:
        out.append(text(x, sy(oy, v) - 5, f"{v:.2f}", 10.5, anchor="middle", fill=MUTED))
    return out


def diff(oy, x, v_from, v_to, x_from, col=INK, w=1.8):
    """Difference arrow at x, from the v_from level (dashed guide from x_from) to v_to."""
    out = [f'<line x1="{x_from:.1f}" y1="{sy(oy, v_from):.1f}" x2="{x+5:.1f}" y2="{sy(oy, v_from):.1f}" stroke="{MUTED}" stroke-dasharray="4 3"/>']
    out.append(arrow(x, sy(oy, v_from), x, sy(oy, v_to), col, w))
    return out


def diff_label(y, formula, value, note="", col=INK):
    out = [text(TX, y, f"{formula} =", 12.5, "600", fill=col),
           text(TX, y + 17, sgn(value), 14, "700", fill=col)]
    if note:
        out.append(text(TX + 48, y + 17, note, 11.5, fill=MUTED))
    return out


TOP = 12
ROWH = 272


def headers():
    return []


def write(name, svg, H):
    path = f"{OUTDIR}/{name}.svg"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Segoe UI, Helvetica, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="{BG}"/>'] + svg + ["</svg>"]
    open(path, "w", encoding="utf-8").write("\n".join(out))
    print(path, W, H)


# ================= figure 2: implementations (A. snapshot rule, B. XCal)
PHASES = [(0, 25, Q1BG, "Q1: EC drives CA1"), (25, 75, MINBG, "Minus phase: retrieval from CA3"),
          (75, 99, PLUSBG, "Plus phase: clamped to the answer")]
svg = headers()
oy = TOP + 44
svg.append(text(20, oy - 26, "A. Snapshot rule: activity read at fixed cycles", 17, "600"))
parts, tr = left_panel(oy, PHASES, act)
svg += parts + [tr]
vQ1, vM, vP = act[24], act[74], act[99]
for c, v, col in [(25, vQ1, Q1_COL), (75, vM, MINUS_COL), (99, vP, PLUS_COL)]:
    svg.append(f'<line x1="{sxL(c):.1f}" y1="{oy}" x2="{sxL(c):.1f}" y2="{oy+PH}" stroke="{col}" stroke-width="1" stroke-dasharray="3 3"/>')
    svg.append(dot(sxL(c), sy(oy, v), col, 7))
svg.append(text(sxL(25) + 9, sy(oy, vQ1) + 18, "ActQ1", 12, "600", fill=Q1_COL))
svg.append(text(sxL(75) - 9, sy(oy, vM) + 20, "ActM (guess)", 12, "600", anchor="end", fill=MINUS_COL))
svg.append(text(sxL(99) - 10, sy(oy, vP) + (-12 if vP > vM else 20), "ActP (answer)", 12, "600", anchor="end", fill=PLUS_COL))
parts, xs = right_axes(oy, 3)
svg += parts
bw = 40
gapMP = (xs[1] + xs[2]) / 2           # ActP − ActM arrow, between the ActM and ActP bars
right = xs[2] + bw / 2 + 12           # ActP − ActQ1 arrow, right of the ActP bar
svg += diff(oy, right, vQ1, vP, xs[0])
svg += bar(oy, xs[0], vQ1, Q1_COL, bw, "ActQ1", "cycle 25", outline=Q1_COL)
svg += bar(oy, xs[1], vM, MINUS_COL, bw, "ActM", "cycle 75", outline=MINUS_COL)
svg += bar(oy, xs[2], vP, PLUS_COL, bw, "ActP", "cycle 99", outline=PLUS_COL)
svg += diff(oy, gapMP, vM, vP, xs[1] + bw / 2)
svg.append(f'<line x1="{xs[2]-bw/2:.1f}" y1="{sy(oy, vP):.1f}" x2="{right+5:.1f}" y2="{sy(oy, vP):.1f}" stroke="{MUTED}" stroke-dasharray="4 3"/>')
svg.append(f'<line x1="{RX}" y1="{oy+PH}" x2="{RX+RW}" y2="{oy+PH}" stroke="{MUTED}"/>')
svg += diff_label(oy + 22, "ActP − ActM", vP - vM, "CA3→CA1")
svg += diff_label(oy + 82, "ActP − ActQ1", vP - vQ1, "EC↔CA1")


# ---------------- B. XCal
def kernels(mt):
    w = []
    for t in range(100):
        ss = s = m = 0.0
        for k in range(t, 100):
            x = 1.0 if k == t else 0.0
            ss += (x - ss) / 2; s += (ss - s) / 2; m += (s - m) / mt
        w.append((s, m))
    ss = s = m = 0.0
    for x in act:
        ss += (x - ss) / 2; s += (ss - s) / 2; m += (s - m) / mt
    return [a for a, _ in w], [b for _, b in w], s, m


oy += ROWH
svg.append(text(20, oy - 26, f"B. XCal: running averages of activity (MTau {75})", 17, "600"))
parts, tr = left_panel(oy, PHASES, xact)
svg += parts
res = {mt: kernels(mt) for mt in MTS}
ONE = 75                          # the one MTau shown; the rest are the sweep's other values, in grey
ONE_COL = MINUS_COL
OTHER = "#a3acb5"
for mt in MTS:                    # other sweep values: thin grey outlines, no fill
    if mt == ONE:
        continue
    w = res[mt][1]; pk = max(w)
    svg.append('<polyline points="' + " ".join(f"{sxL(t):.1f},{oy + PH - w[t]/pk*PH*0.92:.1f}" for t in range(100)) + f'" fill="none" stroke="{OTHER}" stroke-width="1.2" stroke-dasharray="4 3"/>')
w = res[ONE][1]; pk = max(w)
pts = [(sxL(t), oy + PH - w[t] / pk * PH * 0.92) for t in range(100)]
d = f"M{sxL(0):.1f},{oy+PH:.1f}" + "".join(f"L{x:.1f},{y:.1f}" for x, y in pts) + f"L{sxL(99):.1f},{oy+PH:.1f}Z"
svg.append(f'<path d="{d}" fill="{ONE_COL}" fill-opacity="0.16" stroke="none"/>')
svg.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="none" stroke="{ONE_COL}" stroke-width="2.4"/>')
wS = res[MTS[0]][0]; pk = max(wS)
pts = [(sxL(t), oy + PH - wS[t] / pk * PH * 0.92) for t in range(100)]
d = f"M{sxL(0):.1f},{oy+PH:.1f}" + "".join(f"L{x:.1f},{y:.1f}" for x, y in pts) + f"L{sxL(99):.1f},{oy+PH:.1f}Z"
svg.append(f'<path d="{d}" fill="{AVGS_COL}" fill-opacity="0.22" stroke="none"/>')
svg.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for (x, y), v in zip(pts, wS) if v > 0.005 * pk) + f'" fill="none" stroke="{AVGS_COL}" stroke-width="2.4"/>')
svg.append(tr)
# window labels
svg.append(text(sxL(44), sy(oy, 0.22), f"AvgM window (MTau {ONE})", 12, "600", fill=ONE_COL))
carry = 1 - sum(res[ONE][1])

svg.append(text(sxL(99) + 8, oy + 20, "AvgS", 12, "600", fill=AVGS_COL))
svg.append(text(sxL(99) + 8, oy + 35, "window", 12, "600", fill=AVGS_COL))
# right: AvgM (minus) then AvgS (plus), difference arrow in the gap, as in the other panels
parts, xs = right_axes(oy, 3)
svg += parts
vS, vMx = xS, xM                  # the sim's own values at the end of cycle 99
bw = 46
svg += diff(oy, (xs[0] + xs[1]) / 2, vMx, vS, xs[0])
svg += bar(oy, xs[0], vMx, ONE_COL, bw, "AvgM", f"MTau {ONE}", outline=ONE_COL)
svg += bar(oy, xs[1], vS, AVGS_COL, bw, "AvgS", "short window", outline=AVGS_COL)
svg.append(f'<line x1="{RX}" y1="{oy+PH}" x2="{RX+RW}" y2="{oy+PH}" stroke="{MUTED}"/>')
svg += diff_label(sy(oy, (vS + vMx) / 2) - 4, "AvgS − AvgM", vS - vMx)
svg.append(text(TX, sy(oy, (vS + vMx) / 2) + 34, "both read at cycle 99", 11.5, fill=MUTED))
svg.append(text(TX, sy(oy, (vS + vMx) / 2) + 50, "learning uses", 11.5, fill=MUTED))
svg.append(text(TX, sy(oy, (vS + vMx) / 2) + 65, f"AvgSLrn = {xSLrn:.2f}", 11.5, fill=MUTED))
# legend
gy = oy + PH + 62
gx = LX
svg.append(text(gx, gy, "Averaging windows (each scaled to its peak):", 12, fill=MUTED))
gx += 262
svg.append(f'<rect x="{gx}" y="{gy-10}" width="20" height="12" fill="{AVGS_COL}" fill-opacity="0.18" stroke="{AVGS_COL}" stroke-width="2"/>' + text(gx + 26, gy, "AvgS", 12))
gx += 68
svg.append(f'<rect x="{gx}" y="{gy-10}" width="20" height="12" fill="{ONE_COL}" fill-opacity="0.18" stroke="{ONE_COL}" stroke-width="2"/>' + text(gx + 26, gy, f"AvgM, MTau {ONE} (shown)", 12))
gx += 182
others = ", ".join(str(m) for m in MTS if m != ONE)
svg.append(f'<line x1="{gx}" y1="{gy-4}" x2="{gx+22}" y2="{gy-4}" stroke="{OTHER}" stroke-width="1.6" stroke-dasharray="4 3"/>' + text(gx + 28, gy, f"AvgM at other MTau values from the sweep ({others})", 12, fill=MUTED))

gy += 20
svg.append(text(LX, gy, f"Windows are shown within this trial only: averages are not reset between trials, so the MTau {ONE} AvgM window continues into the previous trial ({carry*100:.0f}% of its weight).", 12, fill=MUTED))
write("fig_error_implementations", svg, gy + 18)
print(f"ActQ1 {vQ1:.3f} ActM {vM:.3f} ActP {vP:.3f} AvgS {vS:.3f}", {mt: round(res[mt][3], 3) for mt in MTS})
