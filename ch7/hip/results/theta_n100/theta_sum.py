# Summarize Branden's theta conditions (both gates at k): mean, 95% CI and
# Welch t-test vs discrete (k = -1) with Holm correction, for each measure.
# Usage: python theta_sum.py <theta_runs.csv> <summary.csv>
import csv, math, sys
from collections import defaultdict

rows = list(csv.DictReader(open(sys.argv[1])))
MEAS = ["TstABMem", "TstACMem", "TstLureMem", "firstPerfect", "lastEpoch"]
by = defaultdict(lambda: defaultdict(list))
order = []
for r in rows:
    if r["cond"] not in order:
        order.append(r["cond"])
    for m in MEAS:
        by[r["cond"]][m].append(float(r[m]))


def ms(x):
    n = len(x); m = sum(x) / n
    v = sum((a - m) ** 2 for a in x) / (n - 1)
    return n, m, v


def tcdf_two_sided(t, df):
    # two-sided p for Student t via the regularized incomplete beta function
    x = df / (df + t * t)
    return betainc(df / 2, 0.5, x)


def betainc(a, b, x):
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(lbeta + a * math.log(x) + b * math.log(1 - x))
    if x < (a + 1) / (a + b + 2):
        return front * cf(a, b, x) / a
    return 1 - front * cf(b, a, 1 - x) / b


def cf(a, b, x):
    tiny = 1e-300
    c, d = 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d if abs(d) > tiny else tiny); h = d
    for m in range(1, 300):
        m2 = 2 * m
        for num in (m * (b - m) * x / ((a + m2 - 1) * (a + m2)), -(a + m) * (a + b + m) * x / ((a + m2) * (a + m2 + 1))):
            d = 1 + num * d; d = 1 / (d if abs(d) > tiny else tiny)
            c = 1 + num / c; c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1) < 1e-12:
            break
    return h


def tcrit(df):
    lo, hi = 1.0, 10.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if tcdf_two_sided(mid, df) > 0.05: lo = mid
        else: hi = mid
    return (lo + hi) / 2


base = "both_k-1"
out = [["cond", "k", "measure", "n", "mean", "sem", "ci95_lo", "ci95_hi", "diff_vs_discrete", "welch_t", "welch_df", "p", "p_holm"]]
for m in MEAS:
    nb, mb, vb = ms(by[base][m])
    res = []
    for c in order:
        n, mu, v = ms(by[c][m]); se = math.sqrt(v / n); h = tcrit(n - 1) * se
        row = [c, c.split("_k")[1], m, n, f"{mu:.4f}", f"{se:.4f}", f"{mu-h:.4f}", f"{mu+h:.4f}"]
        if c == base:
            row += ["", "", "", "", ""]
        else:
            s2 = v / n + vb / nb
            if s2 == 0:
                t, df, p = 0.0, n + nb - 2, 1.0
            else:
                t = (mu - mb) / math.sqrt(s2)
                df = s2 ** 2 / ((v / n) ** 2 / (n - 1) + (vb / nb) ** 2 / (nb - 1))
                p = tcdf_two_sided(abs(t), df)
            row += [f"{mu-mb:+.4f}", f"{t:.3f}", f"{df:.1f}", p, None]
            res.append(row)
        out.append(row)
    # Holm over the six comparisons for this measure
    srt = sorted(res, key=lambda r: r[11]); run = 0.0; k = len(srt)
    for i, r in enumerate(srt):
        run = max(run, min(1.0, (k - i) * r[11])); r[12] = f"{run:.3g}"
    for r in res:
        r[11] = f"{r[11]:.3g}"
csv.writer(open(sys.argv[2], "w", newline="")).writerows(out)
for r in out:
    if r[2] in ("measure", "TstABMem", "firstPerfect"):
        print(",".join(str(x) for x in r))
