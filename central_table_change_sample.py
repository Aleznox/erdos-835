"""Reemplazo con cambio de tablas, muestra de coste (corrida 2026-12-21 22:17).

Definiciones desde cero: vertices Z17; un starter es un emparejamiento de los
16 residuos no nulos con diferencias circulares 1..8 una vez cada una. Una
tabla para (central, vecino) son 40 ternas, una por orbita de traslacion,
que cubren exactamente las 120 aristas fuera de ambos emparejamientos.

Unidad: en la configuracion 0 de central_six_configs.json, fijar 3 tablas,
liberar 2 vecinos y re-elegir la tabla de un cuarto vecino que se queda.
Enumerar TODAS las tablas de ese vecino compatibles con las 3 fijas
(DLX propio, dlx_fresh.c) para las 60 combinaciones (vecino re-elegido x
par omitido). La tabla original es el control: debe aparecer siempre.
"""
import itertools, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TRIPLES = list(itertools.combinations(range(17), 3))
EDGES = list(itertools.combinations(range(17), 2))
EIDX = {e: i for i, e in enumerate(EDGES)}

def orbit_rep(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)

ORBITS = sorted({orbit_rep(t) for t in TRIPLES})
OIDX = {o: i for i, o in enumerate(ORBITS)}
TRIPLE_ORBIT = [OIDX[orbit_rep(t)] for t in TRIPLES]
TRIPLE_EDGES = [[EIDX[e] for e in itertools.combinations(t, 2)] for t in TRIPLES]

def missing_edges(table):
    covered = set()
    for i in table:
        covered.update(TRIPLE_EDGES[i])
    return set(range(136)) - covered

def solve_table(central_missing, neighbour_missing, forbidden_triples, cap=100000):
    """All tables for (central, neighbour) avoiding forbidden triple ids."""
    banned_edges = central_missing | neighbour_missing
    col_of_edge = {}
    for e in range(136):
        if e not in banned_edges:
            col_of_edge[e] = len(col_of_edge)
    assert len(col_of_edge) == 120
    rows = []
    for tid, t in enumerate(TRIPLES):
        if tid in forbidden_triples:
            continue
        es = TRIPLE_EDGES[tid]
        if any(e in banned_edges for e in es):
            continue
        rows.append((tid, [col_of_edge[e] for e in es] + [120 + TRIPLE_ORBIT[tid]]))
    inp = [f"160 {len(rows)} {cap}"]
    for tid, cols in rows:
        inp.append(f"{tid} {len(cols)} " + " ".join(map(str, cols)))
    t0 = time.time()
    p = subprocess.run([f"{HERE}/dlx_fresh"], input="\n".join(inp),
                       capture_output=True, text=True, timeout=120)
    dt = time.time() - t0
    sols = [sorted(map(int, line.split())) for line in p.stdout.strip().splitlines() if line.strip()]
    nodes = int(p.stderr.split()[1])
    return sols, nodes, dt, len(rows)

def verify_table(table, central_missing, neighbour_missing, forbidden):
    assert len(table) == 40 and len(set(table)) == 40
    assert not (set(table) & forbidden)
    assert len({TRIPLE_ORBIT[i] for i in table}) == 40
    assert missing_edges(table) == central_missing | neighbour_missing

def main():
    cfgs = json.load(open(f"{HERE}/central_six_configs.json"))
    cfg = cfgs[0]
    missings = [missing_edges(t) for t in cfg["tables"]]
    central = set.intersection(*missings)
    neighbours = [m - central for m in missings]
    assert len(central) == 8 and all(len(n) == 8 for n in neighbours)
    # starters: diferencias 1..8
    for m in [central] + neighbours:
        diffs = sorted(min((EDGES[e][1] - EDGES[e][0]) % 17,
                           (EDGES[e][0] - EDGES[e][1]) % 17) for e in m)
        assert diffs == list(range(1, 9)), diffs
    for i, t in enumerate(cfg["tables"]):
        verify_table(t, central, neighbours[i], set())

    tasks = []
    for k in range(6):                      # vecino cuya tabla se re-elige
        others = [i for i in range(6) if i != k]
        for omit in itertools.combinations(others, 2):
            fixed = [i for i in others if i not in omit]
            tasks.append((k, omit, fixed))

    def run(task):
        k, omit, fixed = task
        forbidden = set()
        for i in fixed:
            forbidden.update(cfg["tables"][i])
        sols, nodes, dt, nrows = solve_table(central, neighbours[k], forbidden)
        for s in sols:
            verify_table(s, central, neighbours[k], forbidden)
        original = sorted(cfg["tables"][k])
        return {"rechoose": k, "omit": list(omit), "fixed": fixed,
                "candidate_rows": nrows, "tables_found": len(sols),
                "original_present": original in sols,
                "alternative_tables": [s for s in sols if s != original],
                "nodes": nodes, "seconds": round(dt, 3)}

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(run, tasks))
    total = time.time() - t0
    alt = sum(len(r["alternative_tables"]) for r in results)
    out = {"config": 0, "central_neighbours": cfg["neighbours"],
           "tasks": len(results), "wall_seconds": round(total, 2),
           "all_originals_present": all(r["original_present"] for r in results),
           "total_alternative_tables": alt,
           "tasks_with_alternatives": sum(1 for r in results if r["alternative_tables"]),
           "nodes_median": sorted(r["nodes"] for r in results)[len(results) // 2],
           "nodes_max": max(r["nodes"] for r in results),
           "seconds_max": max(r["seconds"] for r in results),
           "results": results}
    json.dump(out, open(f"{HERE}/central_table_change_sample.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "results"}, indent=1))
    for r in results:
        if r["alternative_tables"]:
            print("ALT", r["rechoose"], r["omit"], len(r["alternative_tables"]))

if __name__ == "__main__":
    main()
