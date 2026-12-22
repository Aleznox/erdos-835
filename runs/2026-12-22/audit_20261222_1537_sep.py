#!/usr/bin/env python3
"""Cutting-plane separation: basic LP + per-candidate packing cuts
|V|=4 (<=y) and |V|=5 (<=2y), adding top violated/near-violated cuts each
round, on closed samples 0 and 3 (largest |V|=5 violations in the
diagnostic audit_20261222_1537.py: 0.527 and 0.231).
Alpha values reverified by brute force below. Outcomes:
- infeasible  -> sound filter discards that closed sample (promising);
- feasible, no violated cut -> family cannot discard that sample;
- iteration/time cap -> inconclusive, violation trend recorded.
"""
import importlib.util, json, time
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy import sparse

# brute-force alpha: max pairwise edge-disjoint triples inside a k-set
for k,alpha in ((4,1),(5,2),(6,4)):
    tris=list(combinations(range(k),3))
    best=0
    def rec(i,used,n):
        global best
        best=max(best,n)
        for j in range(i,len(tris)):
            es={tuple(sorted(e)) for e in combinations(tris[j],2)}
            if es.isdisjoint(used): rec(j+1,used|es,n+1)
    rec(0,set(),0); assert best==alpha,(k,best,alpha)
print("alpha brute-force ok {4:1,5:2,6:4}",flush=True)

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("base1457",HERE/"audit_20261222_1457.py")
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
S,TRIPLES,ALL_EDGES,EIDX=B.S,B.TRIPLES,B.ALL_EDGES,B.EIDX
TRI_EDGES,TRI_ORBIT,CENTRAL=B.TRI_EDGES,B.TRI_ORBIT,B.CENTRAL
TIDX={t:i for i,t in enumerate(TRIPLES)}
ALPHA={4:1,5:2}
VGROUPS={k:[[TIDX[t] for t in combinations(V,3)] for V in combinations(range(17),k)]
         for k in (4,5)}
INC={}
for k in (4,5):
    inc=np.zeros((len(VGROUPS[k]),len(TRIPLES)))
    for r,tids in enumerate(VGROUPS[k]): inc[r,tids]=1.0
    INC[k]=inc

def solve_sep(case):
    name,kept_nbs,forbidden=case
    t0=time.time(); cands=B.candidates_for(kept_nbs)
    xs=[]; x_index={}
    for ci,nb in enumerate(cands):
        blocked=S[CENTRAL]|S[nb]
        for tid in range(len(TRIPLES)):
            if tid in forbidden: continue
            if any(e in blocked for e in TRI_EDGES[tid]): continue
            x_index[(ci,tid)]=len(xs); xs.append((ci,tid))
    nx,ny=len(xs),len(cands); nvar=nx+ny
    rows,cols,data,rhs=[],[],[],[]
    def add_eq(terms,b):
        r=len(rhs); rhs.append(b)
        for c,v in terms: rows.append(r); cols.append(c); data.append(v)
    add_eq([(nx+ci,1.0) for ci in range(ny)],3.0)
    by_c_orbit,by_c_edge,by_triple={},{},{}
    for xi,(ci,tid) in enumerate(xs):
        by_c_orbit.setdefault((ci,TRI_ORBIT[tid]),[]).append(xi)
        by_triple.setdefault(tid,[]).append(xi)
        for e in TRI_EDGES[tid]: by_c_edge.setdefault((ci,EIDX[e]),[]).append(xi)
    for ci,nb in enumerate(cands):
        blocked=S[CENTRAL]|S[nb]
        for o in range(40):
            add_eq([(xi,1.0) for xi in by_c_orbit.get((ci,o),[])]+[(nx+ci,-1.0)],0.0)
        for e in ALL_EDGES:
            if e in blocked: continue
            add_eq([(xi,1.0) for xi in by_c_edge.get((ci,EIDX[e]),[])]+[(nx+ci,-1.0)],0.0)
    Aeq=sparse.csr_matrix((data,(rows,cols)),shape=(len(rhs),nvar))
    base_rows=[]
    for tid,xis in by_triple.items(): base_rows.append(([(xi,1.0) for xi in xis],1.0))
    for e in ALL_EDGES:
        if e in S[CENTRAL]: continue
        base_rows.append(([(nx+ci,1.0) for ci,nb in enumerate(cands) if e in S[nb]],1.0))
    cuts=set(); history=[]; outcome="cap"
    for it in range(9):
        all_rows=base_rows+list(cuts_rows(cuts,x_index,nx)) if cuts else base_rows
        rows,cols,data,ub=[],[],[],[]
        for terms,b in all_rows:
            r=len(ub); ub.append(b)
            for c,v in terms: rows.append(r); cols.append(c); data.append(v)
        Aub=sparse.csr_matrix((data,(rows,cols)),shape=(len(ub),nvar))
        ts=time.time()
        res=linprog(c=np.zeros(nvar),A_ub=Aub,b_ub=np.array(ub),A_eq=Aeq,
                    b_eq=np.array(rhs),bounds=[(0,None)]*nx+[(0,1)]*ny,
                    method="highs",options={"time_limit":150.0})
        rec={"iter":it,"cuts_total":len(cuts),"status":int(res.status),
             "solve_s":round(time.time()-ts,2),"elapsed_s":round(time.time()-t0,2)}
        if res.status!=0:
            rec["message"]=str(res.message); history.append(rec)
            outcome="infeasible" if res.status==2 else f"status{res.status}"
            print(name,json.dumps(rec),flush=True); break
        x,y=res.x[:nx],res.x[nx:]
        X=np.zeros((len(TRIPLES),ny))
        X[[tid for _,tid in xs],[ci for ci,_ in xs]]=x
        cand_cuts=[]
        for k in (4,5):
            viol=INC[k]@X-ALPHA[k]*y[None,:]
            rec[f"perc{k}_max_violation"]=round(float(viol.max()),6)
            rec[f"perc{k}_n_violated"]=int((viol>1e-6).sum())
            flat=np.argpartition(viol.ravel(),-400)[-400:]
            for f in flat:
                r,c=divmod(int(f),ny)
                if viol[r,c]>-0.005 and (k,r,c) not in cuts:
                    cand_cuts.append((float(viol[r,c]),k,r,c))
        history.append(rec); print(name,json.dumps(rec),flush=True)
        if rec["perc4_max_violation"]<=1e-6 and rec["perc5_max_violation"]<=1e-6:
            outcome="feasible_no_violation"; break
        if time.time()-t0>400: outcome="time_cap"; break
        cand_cuts.sort(reverse=True)
        added=0
        for v,k,r,c in cand_cuts[:600]:
            if (k,r,c) not in cuts: cuts.add((k,r,c)); added+=1
        rec["cuts_added_next"]=added
        if added==0: outcome="no_new_cuts"; break
    out={"case":name,"kept":kept_nbs,"candidates":ny,"outcome":outcome,
         "history":history,"wall_s":round(time.time()-t0,2)}
    print("DONE",name,outcome,"wall",out["wall_s"],flush=True)
    return out

def cuts_rows(cuts,x_index,nx):
    for k,r,ci in cuts:
        terms=[(x_index[(ci,tid)],1.0) for tid in VGROUPS[k][r]
               if (ci,tid) in x_index]
        yield (terms+[(nx+ci,-float(ALPHA[k]))],0.0)

if __name__=="__main__":
    cases=[]
    for idx in (0,3):
        kept,forb=B.setup(idx); cases.append((f"sample{idx}",kept,forb))
    t0=time.time()
    with Pool(2) as pool: results=pool.map(solve_sep,cases)
    summary={"results":results,"runtime_s":round(time.time()-t0,2)}
    (HERE/"audit_20261222_1537_sep.json").write_text(json.dumps(summary,indent=1))
    print("SUMMARY",[(r["case"],r["outcome"],r["wall_s"]) for r in results],
          "runtime",summary["runtime_s"],flush=True)
