import re,sys,glob,math,os
for f in sorted(glob.glob(sys.argv[1]+"/k*_j*.log")):
    rows=[dict(re.findall(r"(\w+)=([-\w.]+)",l)) for l in open(f) if l.startswith("JIT")]
    if not rows: continue
    def ms(k):
        v=[float(r[k]) for r in rows]; n=len(v); m=sum(v)/n; se=math.sqrt(sum((x-m)**2 for x in v)/(n-1)/n) if n>1 else 0
        return f"{m:6.3f}±{1.984*se:.3f}"
    nl=sum(float(r["firstPerfect"])>=10 for r in rows); acl=sum(float(r["AC"])<1 for r in rows)
    print(f"{os.path.basename(f):12s} n={len(rows):3d} AB {ms('AB')} AC {ms('AC')} epochs {ms('lastEpoch')} firstPerfect {ms('firstPerfect')} noAB {nl:3d} ACfail {acl:3d}")
