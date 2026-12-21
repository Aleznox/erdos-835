#!/usr/bin/env python3
"""Nueva semilla 837: tupla central+6, reemplazo guiado del sexto y séptimo.

Carril A, 2026-12-21. Misma receta que seed835 + método 21:27:
shuffle random.Random(837), greedy disjunto; enumerar TODAS las tablas de
cada par (central, vecino) con enumerate.c nativo (cada tabla reverificada
desde definiciones por central_neighbors.run); contar elecciones de 5;
para cada elección compatible de 5, probar TODOS los starters disjuntos
como sexto alternativo (cap 1 evitando las 200 ternas); para cada
configuración central+6 hallada, probar TODOS los séptimos disjuntos.
Un negativo solo excluye estas elecciones; no demuestra imposibilidad
de central+7 ni descarta orden 17.
"""
import itertools, json, multiprocessing as mp, random, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from starters import starters
from central_neighbors import run, verify_table, TRIPLES
from central_replace_sixth import try_alt, all_choices

SEED = 837
def main():
    t0=time.time(); S=[set(m) for m in starters(17)]
    idx=list(range(len(S))); random.Random(SEED).shuffle(idx)
    chosen=[]
    for i in idx:
        if all(S[i].isdisjoint(S[j]) for j in chosen):
            chosen.append(i)
            if len(chosen)==7: break
    assert len(chosen)==7
    print("chosen",chosen,flush=True)
    result=run("seed837",S[chosen[0]],[S[i] for i in chosen[1:]],HERE/"enumerate_native")
    fams=[json.load(open(HERE/f"central_seed837_tables{k}.json")) for k in range(6)]
    central,neigh=chosen[0],chosen[1:]
    tasks=[]; meta={}
    for omit in range(6):
        keep=[k for k in range(6) if k!=omit]
        choices=all_choices(fams,keep)
        base=[S[central]]+[S[neigh[k]] for k in keep]
        alts=[i for i,s in enumerate(S) if all(s.isdisjoint(b) for b in base)]
        assert neigh[omit] in alts
        meta[omit]={"choices5":len(choices),"alts":len(alts)}
        for cn,ch in enumerate(choices):
            used=set()
            for pos,k in enumerate(keep): used.update(fams[k][ch[pos]])
            assert len(used)==200
            for alt in alts:
                tasks.append(("seed837",central,omit,cn,alt,frozenset(used)))
        print("omit",omit,meta[omit],flush=True)
    print("tasks",len(tasks),flush=True)
    with mp.Pool(4) as pool:
        res=pool.map(try_alt,tasks,chunksize=16)
    found=[r for r in res if r[4]=="found"]
    timeouts=[r for r in res if r[4]=="timeout"]
    print("found",len(found),"timeouts",len(timeouts),flush=True)
    configs=[]
    for name,omit,cn,alt,status,table,dt in found:
        keep=[k for k in range(6) if k!=omit]
        choices=all_choices(fams,keep); ch=choices[cn]
        neigh6=[neigh[k] for k in keep]+[alt]
        tables=[fams[k][ch[pos]] for pos,k in enumerate(keep)]+[table]
        # reverificación completa desde definiciones
        alltri=set()
        for nb,tb in zip(neigh6,tables):
            verify_table(S[central],S[nb],[TRIPLES[t] for t in tb])
            assert not (set(tb)&alltri); alltri.update(tb)
        assert len(alltri)==240
        for a,b in itertools.combinations([central]+neigh6,2):
            assert S[a].isdisjoint(S[b])
        configs.append({"omit":omit,"choice":cn,"central":central,
                        "neighbours":neigh6,"tables":tables})
        print("CONFIG",central,neigh6,flush=True)
    # séptimo vecino para cada configuración
    seventh=[]
    for ci,cfg in enumerate(configs):
        used=set(t for tb in cfg["tables"] for t in tb)
        base=[S[central]]+[S[n] for n in cfg["neighbours"]]
        alts=[i for i,s in enumerate(S) if all(s.isdisjoint(b) for b in base)]
        tasks7=[("seed837-7",central,ci,0,alt,frozenset(used)) for alt in alts]
        with mp.Pool(4) as pool: res7=pool.map(try_alt,tasks7)
        f7=[r for r in res7 if r[4]=="found"]
        seventh.append({"config":ci,"alts_tried":len(alts),"found":len(f7),
                        "details":[{"alt":r[3],"table":r[5]} for r in f7]})
        print("seventh config",ci,"alts",len(alts),"found",len(f7),flush=True)
    out={"seed":SEED,"chosen":chosen,"families":[len(f) for f in fams],
         "prefixes":result["prefixes"],"subsets":meta,"tasks":len(tasks),
         "timeouts":len(timeouts),"configs":configs,"seventh":seventh,
         "seconds_total":round(time.time()-t0,1)}
    (HERE/"central_seed837_summary.json").write_text(json.dumps(out,indent=1))
    print(json.dumps({k:v for k,v in out.items() if k!="configs"},indent=1))
if __name__=="__main__": main()
