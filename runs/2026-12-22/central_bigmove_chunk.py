"""Chunk acotado del movimiento mayor cfg3 (liberar 3 + cambiar 1 tabla).

Corrida 2026-12-21 23:27: el lanzamiento completo en segundo plano de las
23:17 murio sin checkpoint parcial. Se parte en dos mitades de 30 tareas
(rechoose 0-2 y 3-5) ejecutables en primer plano dentro de una corrida.
Uso: python3 central_bigmove_chunk.py <mitad 0|1>"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed
import central_bigmove_sample as b
from central_table_change_cfg import load_cfg

half = int(sys.argv[1])
cfg, central, neigh = load_cfg(3)
tasks = [t for t in b.tasks() if (t[0] < 3) == (half == 0)]
t0 = time.time()
results = []
partial = f"{b.HERE}/central_bigmove_cfg3_chunk{half}.partial.json"
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = [ex.submit(b.run, cfg, central, neigh, t, 100000) for t in tasks]
    for fut in as_completed(futs):
        results.append(fut.result())
        json.dump({"done": len(results), "of": len(tasks),
                   "wall_seconds": round(time.time() - t0, 2),
                   "results": results}, open(partial, "w"), indent=1)
        print("done", len(results), "/", len(tasks), flush=True)
results.sort(key=lambda r: (r["rechoose"], r["omit"]))
out = {"config": 3, "half": half, "central": cfg["central"],
       "neighbours": cfg["neighbours"], "tasks": len(results),
       "wall_seconds": round(time.time() - t0, 2),
       "all_originals_present": all(r["original_present"] for r in results),
       "any_capped": any(r["capped"] for r in results),
       "total_alternative_tables": sum(len(r["alternative_tables"]) for r in results),
       "tasks_with_alternatives": sum(1 for r in results if r["alternative_tables"]),
       "nodes_median": sorted(r["nodes"] for r in results)[len(results) // 2],
       "nodes_max": max(r["nodes"] for r in results),
       "results": results}
json.dump(out, open(f"{b.HERE}/central_bigmove_cfg3_chunk{half}.json", "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1))
for r in results:
    print("task", r["rechoose"], r["omit"], "tables", r["tables_found"],
          "nodes", r["nodes"], "s", r["seconds"])
