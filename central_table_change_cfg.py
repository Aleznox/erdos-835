"""Reemplazo con cambio de tablas en una configuracion central+6 dada.

Generaliza central_table_change_sample.py + central_table_change_extend.py
(configuracion 0, corrida 2026-12-21 22:17) a cualquier indice de
central_six_configs.json. Fase 1: fijar 3 tablas, liberar 2 vecinos y
re-elegir la tabla de un cuarto (60 combinaciones, enumeracion completa
con dlx_fresh.c; la tabla original es el control). Fase 2: extender cada
tabla alternativa a un 5.º y, si aparece, 6.º vecino probando TODOS los
starters disjuntos (cap 1, exhaustivo en negativos). Toda tabla se
reverifica desde las definiciones. Uso: python3 central_table_change_cfg.py N [fase]
con fase en {1,2,ambas} (defecto ambas); la fase 1 guarda checkpoint JSON
antes de la fase 2 para poder reanudar."""
import itertools, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import central_table_change_sample as m
import central_table_change_extend as e

HERE = m.HERE

def load_cfg(idx):
    if idx == 4:  # configuracion nueva de la corrida 22:57 (desde la 3)
        cfg = json.load(open(f"{HERE}/central_six_configs_cfg3_new.json"))["configs"][0]
    else:
        cfg = json.load(open(f"{HERE}/central_six_configs.json"))[idx]
    miss = [m.missing_edges(t) for t in cfg["tables"]]
    central = set.intersection(*miss)
    neigh = [x - central for x in miss]
    assert len(central) == 8 and all(len(n) == 8 for n in neigh)
    for mm in [central] + neigh:
        diffs = sorted(min((m.EDGES[x][1] - m.EDGES[x][0]) % 17,
                           (m.EDGES[x][0] - m.EDGES[x][1]) % 17) for x in mm)
        assert diffs == list(range(1, 9)), diffs
    for i, t in enumerate(cfg["tables"]):
        m.verify_table(t, central, neigh[i], set())
    return cfg, central, neigh

def phase1(idx, cfg, central, neigh):
    tasks = []
    for k in range(6):
        others = [i for i in range(6) if i != k]
        for omit in itertools.combinations(others, 2):
            fixed = [i for i in others if i not in omit]
            tasks.append((k, omit, fixed))
    def run(task):
        k, omit, fixed = task
        forbidden = set()
        for i in fixed:
            forbidden.update(cfg["tables"][i])
        sols, nodes, dt, nrows = m.solve_table(central, neigh[k], forbidden)
        for s in sols:
            m.verify_table(s, central, neigh[k], forbidden)
        original = sorted(cfg["tables"][k])
        return {"rechoose": k, "omit": list(omit), "fixed": fixed,
                "candidate_rows": nrows, "tables_found": len(sols),
                "original_present": original in sols,
                "alternative_tables": [s for s in sols if s != original],
                "nodes": nodes, "seconds": round(dt, 3)}
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run, tasks))
    out = {"config": idx, "central": cfg["central"],
           "neighbours": cfg["neighbours"], "tasks": len(results),
           "wall_seconds": round(time.time() - t0, 2),
           "all_originals_present": all(r["original_present"] for r in results),
           "total_alternative_tables": sum(len(r["alternative_tables"]) for r in results),
           "tasks_with_alternatives": sum(1 for r in results if r["alternative_tables"]),
           "nodes_median": sorted(r["nodes"] for r in results)[len(results) // 2],
           "nodes_max": max(r["nodes"] for r in results),
           "results": results}
    json.dump(out, open(f"{HERE}/central_table_change_cfg{idx}_sample.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1), flush=True)
    for r in results:
        if r["alternative_tables"]:
            print("ALT", r["rechoose"], r["omit"], len(r["alternative_tables"]), flush=True)
    return out

def phase2(idx, cfg, central, neigh, sample):
    assert len(e.STARTERS) == 3857
    alts = [(r, a) for r in sample["results"] for a in r["alternative_tables"]]
    out = {"config": idx, "alternatives": []}
    t0 = time.time()
    for r, alt in alts:
        kept = r["fixed"] + [r["rechoose"]]
        forbidden = set(alt)
        for i in r["fixed"]:
            forbidden.update(cfg["tables"][i])
        used = set(central)
        for i in kept:
            used |= neigh[i]
        fifth = e.test_candidates(central, forbidden, used)
        hits = [x for x in fifth if x["found"]]
        entry = {"rechoose": r["rechoose"], "omit": r["omit"], "fixed": r["fixed"],
                 "alternative_table": alt, "fifth_candidates": len(fifth),
                 "fifth_found": hits,
                 "fifth_nodes_median": sorted(x["nodes"] for x in fifth)[len(fifth) // 2],
                 "fifth_nodes_max": max(x["nodes"] for x in fifth)}
        for h in hits:
            es = {m.EIDX[tuple(sorted(p))] for p in h["matching"]}
            m.verify_table(h["table"], central, es, forbidden)
            forb6 = forbidden | set(h["table"])
            sixth = e.test_candidates(central, forb6, used | es)
            h["sixth_candidates"] = len(sixth)
            h["sixth_found"] = [x for x in sixth if x["found"]]
            for h6 in h["sixth_found"]:
                es6 = {m.EIDX[tuple(sorted(p))] for p in h6["matching"]}
                m.verify_table(h6["table"], central, es6, forb6)
        out["alternatives"].append(entry)
        json.dump(out, open(f"{HERE}/central_table_change_cfg{idx}_extend.json", "w"), indent=1)
        print("alt rechoose", r["rechoose"], "omit", r["omit"],
              "fifth", len(hits), "/", len(fifth),
              "sixth", [len(h.get("sixth_found", [])) for h in hits], flush=True)
    out["wall_seconds"] = round(time.time() - t0, 2)
    out["total_fifth"] = sum(len(a["fifth_found"]) for a in out["alternatives"])
    out["total_sixth"] = sum(len(h.get("sixth_found", []))
                             for a in out["alternatives"] for h in a["fifth_found"])
    json.dump(out, open(f"{HERE}/central_table_change_cfg{idx}_extend.json", "w"), indent=1)
    print("wall", out["wall_seconds"], "fifth", out["total_fifth"],
          "sixth", out["total_sixth"], flush=True)
    return out

if __name__ == "__main__":
    idx = int(sys.argv[1])
    phase = sys.argv[2] if len(sys.argv) > 2 else "ambas"
    cfg, central, neigh = load_cfg(idx)
    if phase in ("1", "ambas"):
        sample = phase1(idx, cfg, central, neigh)
    else:
        sample = json.load(open(f"{HERE}/central_table_change_cfg{idx}_sample.json"))
    if phase in ("2", "ambas"):
        phase2(idx, cfg, central, neigh, sample)
