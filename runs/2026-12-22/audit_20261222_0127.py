#!/usr/bin/env python3
"""Fresh own-code unit 2026-12-22 01:27 CET.
Close ALL seventh-neighbour candidates of central+6 config given by argv (3 then 4) by complete
exact-cover DFS (scarcest remaining orbit, incremental orbit/edge counts,
depth 40). Config data loaded only as JSON data and reverified from
definitions. Depth-16 node counts of first case cross-checked against
audit_20261222_0057.json. Exhaustion with no depth-40 node verifies
computationally that that config admits no seventh neighbour; it does not
prove central+7 impossible in general."""
import json, sys, time
from collections import Counter
from itertools import combinations
from pathlib import Path
HERE = Path(__file__).resolve().parent
t0 = time.time(); sys.setrecursionlimit(10000)

def starters(p):
    out=[]
    def rec(V,D,M):
        if not V: out.append(M); return
        x=min(V)
        for y in sorted(V-{x}):
            d=min(y-x,p+x-y)
            if d not in D: rec(V-{x,y},D|{d},M+((x,y),))
    rec(set(range(1,p)),set(),()); return out

S=[set(m) for m in starters(17)]; assert len(S)==3857
TRIPLES=list(combinations(range(17),3)); EDGES=set(combinations(range(17),2))
TEDGES=[tuple(combinations(t,2)) for t in TRIPLES]
def orbit(t): return min(tuple(sorted((x-a)%17 for x in t)) for a in t)
ORB=[orbit(t) for t in TRIPLES]; ORBITS=sorted(set(ORB)); assert len(ORBITS)==40
OIDX={o:i for i,o in enumerate(ORBITS)}

cfgs=json.load(open(HERE/"central_six_configs.json"))+json.load(open(HERE/"central_six_configs_cfg3_new.json"))["configs"]
assert len(cfgs)==5
IDX=int(sys.argv[1]); cfg=cfgs[IDX]; central,neigh,tables=cfg["central"],cfg["neighbours"],cfg["tables"]
matchings=[S[central]]+[S[i] for i in neigh]
for a,b in combinations(matchings,2): assert a.isdisjoint(b)
used=set()
for nb,tb in zip(neigh,tables):
    tris=[TRIPLES[t] for t in tb]; assert len(set(tb))==40
    assert Counter(e for t in tris for e in combinations(t,2))==Counter(EDGES-S[central]-S[nb])
    assert Counter(orbit(t) for t in tris)==Counter(ORBITS)
    assert not (used & set(tb)); used.update(tb)
assert len(used)==240
alts=[i for i,s in enumerate(S) if all(s.isdisjoint(m) for m in matchings)]
print("cfg",IDX,"central",central,"neighbours",neigh,"seventh_candidates",len(alts),alts,flush=True)

def run_case(a7):
    forb=S[central]|S[a7]; target=sorted(EDGES-forb); assert len(target)==120
    eidx={e:i for i,e in enumerate(target)}
    cand=[i for i in range(len(TRIPLES)) if i not in used and not any(e in forb for e in TEDGES[i])]
    assert len(cand)==264
    n=len(cand); cedges=[tuple(eidx[e] for e in TEDGES[i]) for i in cand]
    corb=[OIDX[ORB[i]] for i in cand]
    emask=[]
    for es in cedges:
        m=0
        for e in es: m|=1<<e
        emask.append(m)
    conflict=[0]*n
    for i in range(n):
        cm=0
        for j in range(n):
            if corb[j]==corb[i] or (emask[j]&emask[i]): cm|=1<<j
        conflict[i]=cm
    oc=[0]*40; ec=[0]*120
    for j in range(n):
        oc[corb[j]]+=1
        for e in cedges[j]: ec[e]+=1
    used_orb=[False]*40; covered=[False]*120; bad=[0,0]
    nodes=Counter(); dead_o=Counter(); dead_e=Counter(); solution=[]
    def dfs(avail,depth,chosen):
        nodes[depth]+=1
        if bad[0]: dead_o[depth]+=1; return
        if bad[1]: dead_e[depth]+=1; return
        if depth==40: solution.append(list(chosen)); return
        o_min=-1; best=10**9
        for o in range(40):
            if not used_orb[o] and oc[o]<best: best=oc[o]; o_min=o
        a=avail
        while a:
            lsb=a&-a; j=lsb.bit_length()-1; a^=lsb
            if corb[j]!=o_min: continue
            removed=avail&conflict[j]
            used_orb[o_min]=True
            for e in cedges[j]: covered[e]=True
            r=removed
            while r:
                l=r&-r; k=l.bit_length()-1; r^=l
                o=corb[k]; oc[o]-=1
                if oc[o]==0 and not used_orb[o]: bad[0]+=1
                for e in cedges[k]:
                    ec[e]-=1
                    if ec[e]==0 and not covered[e]: bad[1]+=1
            chosen.append(cand[j]); dfs(avail&~conflict[j],depth+1,chosen); chosen.pop()
            r=removed
            while r:
                l=r&-r; k=l.bit_length()-1; r^=l
                o=corb[k]
                if oc[o]==0 and not used_orb[o]: bad[0]-=1
                oc[o]+=1
                for e in cedges[k]:
                    if ec[e]==0 and not covered[e]: bad[1]-=1
                    ec[e]+=1
            for e in cedges[j]: covered[e]=False
            used_orb[o_min]=False
    dfs((1<<n)-1,0,[])
    assert bad==[0,0]
    # independent verification of any solution from definitions
    for sol in solution:
        tris=[TRIPLES[t] for t in sol]
        assert Counter(e for t in tris for e in combinations(t,2))==Counter(EDGES-forb)
        assert Counter(orbit(t) for t in tris)==Counter(ORBITS)
        assert not (used & set(sol))
    return {"nodes_by_depth":dict(sorted(nodes.items())),"total_nodes":sum(nodes.values()),
            "dead_empty_orbit":dict(sorted(dead_o.items())),
            "dead_uncoverable_edge":dict(sorted(dead_e.items())),
            "solutions":solution,"max_depth_reached":max(nodes)}

out={"cfg":IDX,"central":central,"neighbours":neigh,"alts":alts,"per_case":[]}
prev=json.load(open(HERE/"audit_20261222_0057.json"))
matches=[c for c in prev["per_case"] if c["cfg"]==IDX]
prev_cfg0=matches[0] if matches else None
for idx,a7 in enumerate(alts):
    ct=time.time(); r=run_case(a7)
    case={"seventh":a7,"runtime_s":round(time.time()-ct,2),**r}
    if prev_cfg0 and a7==prev_cfg0["seventh"]:
        case["depth16_nodes_match_0057"]=all(
            r["nodes_by_depth"].get(int(d),0)==v for d,v in prev_cfg0["nodes_by_depth"].items())
        assert case["depth16_nodes_match_0057"]
    out["per_case"].append(case)
    print("CASE",idx,"seventh",a7,"nodes",r["total_nodes"],"maxd",r["max_depth_reached"],
          "solutions",len(r["solutions"]),"s",case["runtime_s"],flush=True)
    (HERE/("audit_20261222_0127_cfg%d.json"%IDX)).write_text(json.dumps(out,indent=1))

out["cases_closed"]=len(out["per_case"])
out["total_solutions"]=sum(len(c["solutions"]) for c in out["per_case"])
out["total_nodes"]=sum(c["total_nodes"] for c in out["per_case"])
out["nodes_per_case_min"]=min(c["total_nodes"] for c in out["per_case"])
out["nodes_per_case_max"]=max(c["total_nodes"] for c in out["per_case"])
out["max_depth_overall"]=max(c["max_depth_reached"] for c in out["per_case"])
out["runtime_s"]=round(time.time()-t0,2)
(HERE/("audit_20261222_0127_cfg%d.json"%IDX)).write_text(json.dumps(out,indent=1))
print(json.dumps({k:out[k] for k in ("cases_closed","total_solutions","total_nodes",
  "nodes_per_case_min","nodes_per_case_max","max_depth_overall","runtime_s")},indent=1))
print("DONE")
