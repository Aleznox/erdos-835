#!/usr/bin/env python3
"""Diagnostic: do per-candidate packing cuts |V|=5 (<=2y) / |V|=6 (<=4y)
cut the basic-LP feasible point of closed samples 0-3 / positive control?

If max violation <= 0 on a basic-LP feasible point, that point is feasible
for basic LP + all those cuts, so the family cannot discard that sample.
If violation > 0, separation iterations are warranted (next unit).
Basic LP identical to audit_20261222_1457.py; kept tables reverified there
on import (check_config in setup / positive control below).
"""
import importlib.util, json, time
from itertools import combinations
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
from scipy import sparse

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("base1457", HERE/"audit_20261222_1457.py")
B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
S, TRIPLES, ALL_EDGES, EIDX = B.S, B.TRIPLES, B.ALL_EDGES, B.EIDX
TRI_EDGES, TRI_ORBIT, CENTRAL = B.TRI_EDGES, B.TRI_ORBIT, B.CENTRAL
TIDX = {t:i for i,t in enumerate(TRIPLES)}
ALPHA = {4:1,5:2,6:4}
VGROUPS = {k:[[TIDX[t] for t in combinations(V,3)] for V in combinations(range(17),k)]
           for k in (4,5,6)}
VSETS = {k:list(combinations(range(17),k)) for k in (4,5,6)}

def solve_case(case):
    name, kept_nbs, forbidden = case
    t0=time.time()
    cands = B.candidates_for(kept_nbs)
    xs=[]
    for ci,nb in enumerate(cands):
        blocked = S[CENTRAL]|S[nb]
        for tid in range(len(TRIPLES)):
            if tid in forbidden: continue
            if any(e in blocked for e in TRI_EDGES[tid]): continue
            xs.append((ci,tid))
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
    rows,cols,data,ub=[],[],[],[]
    def add_ub(terms,b):
        r=len(ub); ub.append(b)
        for c,v in terms: rows.append(r); cols.append(c); data.append(v)
    for tid,xis in by_triple.items(): add_ub([(xi,1.0) for xi in xis],1.0)
    for e in ALL_EDGES:
        if e in S[CENTRAL]: continue
        add_ub([(nx+ci,1.0) for ci,nb in enumerate(cands) if e in S[nb]],1.0)
    Aub=sparse.csr_matrix((data,(rows,cols)),shape=(len(ub),nvar))
    res=linprog(c=np.zeros(nvar),A_ub=Aub,b_ub=np.array(ub),A_eq=Aeq,
                b_eq=np.array(rhs),bounds=[(0,None)]*nx+[(0,1)]*ny,
                method="highs",options={"time_limit":180.0})
    out={"case":name,"kept":kept_nbs,"candidates":ny,"x_vars":nx,
         "status":int(res.status),"message":str(res.message),
         "wall_s":round(time.time()-t0,2)}
    if res.status==0:
        x,y=res.x[:nx],res.x[nx:]
        out["y_top"]=[[int(cands[i]),round(float(y[i]),4)] for i in np.argsort(-y)[:8]]
        X=np.zeros((len(TRIPLES),ny))
        X[[tid for _,tid in xs],[ci for ci,_ in xs]]=x
        for k in (4,5,6):
            inc=np.zeros((len(VGROUPS[k]),len(TRIPLES)))
            for r,tids in enumerate(VGROUPS[k]): inc[r,tids]=1.0
            lhs=inc@X
            viol=lhs-ALPHA[k]*y[None,:]
            r,c=np.unravel_index(np.argmax(viol),viol.shape)
            out[f"perc{k}_max_violation"]=round(float(viol[r,c]),6)
            out[f"perc{k}_argmax"]={"V":list(VSETS[k][r]),"candidate":int(cands[c]),
                "lhs":round(float(lhs[r,c]),6),"y":round(float(y[c]),6),
                "bound":ALPHA[k]}
            out[f"perc{k}_n_violated_gt_1e-6"]=int((viol>1e-6).sum())
            out[f"perc{k}_n_violated_gt_0.01"]=int((viol>0.01).sum())
    print(json.dumps(out),flush=True)
    return out

if __name__=="__main__":
    cases=[]
    for idx in range(4):
        kept,forb=B.setup(idx); cases.append((f"sample{idx}",kept,forb))
    kept_pos=B.neigh[:3]
    forb_pos=set().union(*[set(t) for t in B.tables[:3]])
    B.check_config(kept_pos,B.tables[:3])
    cases.append(("positive_cfg3",kept_pos,forb_pos))
    t0=time.time()
    with Pool(3) as pool: results=pool.map(solve_case,cases)
    summary={"results":results,"runtime_s":round(time.time()-t0,2)}
    (HERE/"audit_20261222_1537.json").write_text(json.dumps(summary,indent=1))
    print("SUMMARY",[(r["case"],r["status"],r.get("perc5_max_violation"),
          r.get("perc6_max_violation")) for r in results],
          "runtime",summary["runtime_s"],flush=True)
