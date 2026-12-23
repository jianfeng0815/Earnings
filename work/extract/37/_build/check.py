import json, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
F = json.load(open(sys.argv[1], encoding="utf-8"))["facts"]
g = collections.defaultdict(list)
for f in F: g[(f["m"], f["q"], f["kind"])].append(f)
print("== groups with differing values")
for k, v in g.items():
    vals = {round(x["value"], 6) for x in v}
    if len(vals) > 1: print(k, [(x.get("restated_in"), x["raw"]) for x in v])
def V(m, q, k):
    v = [x for x in g.get((m, q, k), []) if not x.get("restated_in")]
    return v[0]["value"] if v else None
def anyV(m,q,k):
    v=g.get((m,q,k)); return v[0]["value"] if v else None
print("== segment sums")
for (m,q,k),v in g.items():
    if m=="rev" and k in("YTD6","YTD12"):
        r=anyV("rev",q,k); a=[anyV(x,q,k) for x in("rev_mobile","rev_web","rev_other")]; b=[anyV(x,q,k) for x in("rev_dom","rev_os")]
        if None not in a and abs(sum(a)-r)>0.01: print("prod",q,k,sum(a),r)
        if None not in b and abs(sum(b)-r)>0.01: print("geo",q,k,sum(b),r)
        c=[anyV(x,q,k) for x in("rev_self","rev_joint")]
        if None not in c and abs(sum(c)-r)>0.01: print("mode",q,k)
        gm=anyV("rev_game",q,k); o=anyV("rev_other",q,k)
        if gm and o is not None and abs(gm+o-r)>0.01 and abs(gm-r)>0.01: print("game",q,k,gm,o,r)
print("== quarter sums vs YTD")
for y in range(2023,2027):
    for m in ("rev","np","np_ded","ocf"):
        qs=[anyV(m,f"{y}Q{i}","Q") for i in range(1,5)]
        h=anyV(m,f"{y}Q2","YTD6"); n=anyV(m,f"{y}Q3","YTD9"); a=anyV(m,f"{y}Q4","YTD12")
        if None not in qs[:2] and h is not None and abs(qs[0]+qs[1]-h)>0.01: print(y,m,"H1",qs[0]+qs[1],h)
        if None not in qs[:3] and n is not None and abs(sum(qs[:3])-n)>0.01: print(y,m,"9M",sum(qs[:3]),n)
        if None not in qs and a is not None and abs(sum(qs)-a)>0.01: print(y,m,"FY",sum(qs),a)
        if n is not None and h is not None and qs[2] is not None and abs(n-h-qs[2])>0.01: print(y,m,"Q3=9M-H1",n-h,qs[2])
print("== Q1 IS rev vs main"); 
for f in F:
    if f["m"] in("gm_game","gm_mobile","gm_web","gm_dom","gm_os") and not(0<f["value"]<100): print("bad gm",f)
for m in sorted({f["m"] for f in F}):
    print(m, sorted({(f["q"],f["kind"]) for f in F if f["m"]==m and not f.get("restated_in")}))
