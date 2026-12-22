"""Movimiento mayor sobre cfg3: liberar 3 vecinos y re-elegir 1 tabla.

Corrida 2026-12-21 23:17. La receta anterior (liberar 2 + cambiar 1 tabla)
solo dio la arista cfg3<->cfg4. Aqui se muestrea el coste de liberar 3
vecinos fijando solo 2 tablas y re-eligiendo la tabla de un tercer vecino
que se queda: 60 combinaciones (6 re-elegidos x 10 ternas omitidas).
Primero una sonda con cap para no enumerar sin estimacion; si la sonda
completa con pocas tablas, se enumeran las 60 completas.
Uso: python3 central_bigmove_sample.py sonda|completo"""
import itertools, json, sys, time
from concurrent.futures import ThreadPoolExecutor
import central_table_change_sample as m
from central_table_change_cfg import load_cfg

HERE = m.HERE

def tasks():
    out = []
    for k in range(6):
        others = [i for i in range(6) if i != k]
        for omit in itertools.combinations(others, 3):
            fixed = [i for i in others if i not in omit]
            out.append((k, omit, fixed))
    return out

def run(cfg, central, neigh, task, cap):
    k, omit, fixed = task
    forbidden = set()
    for i in fixed:
        forbidden.update(cfg["tables"][i])
    sols, nodes, dt, nrows = m.solve_table(central, neigh[k], forbidden, cap=cap)
    for s in sols:
        m.verify_table(s, central, neigh[k], forbidden)
    original = sorted(cfg["tables"][k])
    return {"rechoose": k, "omit": list(omit), "fixed": fixed,
            "candidate_rows": nrows, "tables_found": len(sols),
            "cap": cap, "capped": len(sols) >= cap,
            "original_present": original in sols,
            "alternative_tables": [s for s in sols if s != original],
            "nodes": nodes, "seconds": round(dt, 3)}

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "sonda"
    cfg, central, neigh = load_cfg(3)
    all_tasks = tasks()
    if mode == "sonda":
        # una tarea por vecino re-elegido, omitiendo las 3 primeras posiciones
        sample = [t for t in all_tasks if t[1] == tuple(i for i in range(6) if i != t[0])[:3]]
        cap = 50
    else:
        sample, cap = all_tasks, 100000
    t0 = time.time()
    from concurrent.futures import as_completed
    results = []
    name_partial = f"{HERE}/central_bigmove_cfg3_{mode}.partial.json"
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(run, cfg, central, neigh, t, cap) for t in sample]
        for fut in as_completed(futs):
            results.append(fut.result())
            json.dump({"done": len(results), "of": len(sample),
                       "wall_seconds": round(time.time() - t0, 2),
                       "results": results}, open(name_partial, "w"), indent=1)
            print("done", len(results), "/", len(sample), flush=True)
    results.sort(key=lambda r: (r["rechoose"], r["omit"]))
    out = {"config": 3, "mode": mode, "central": cfg["central"],
           "neighbours": cfg["neighbours"], "tasks": len(results),
           "wall_seconds": round(time.time() - t0, 2),
           "all_originals_present": all(r["original_present"] for r in results),
           "any_capped": any(r["capped"] for r in results),
           "total_alternative_tables": sum(len(r["alternative_tables"]) for r in results),
           "tasks_with_alternatives": sum(1 for r in results if r["alternative_tables"]),
           "nodes_median": sorted(r["nodes"] for r in results)[len(results) // 2],
           "nodes_max": max(r["nodes"] for r in results),
           "seconds_max": max(r["seconds"] for r in results),
           "results": results}
    name = f"{HERE}/central_bigmove_cfg3_{mode}.json"
    json.dump(out, open(name, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1))
    for r in results:
        print("task", r["rechoose"], r["omit"], "tables", r["tables_found"],
              "capped", r["capped"], "nodes", r["nodes"], "s", r["seconds"])
