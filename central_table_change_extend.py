"""Extender a 5.º (y si aparece, 6.º) vecino las tablas alternativas de
central_table_change_sample.json (configuracion 0). Starters generados
desde la definicion; DLX propio cap 1 por candidato, exhaustivo en los
negativos. Corrida 2026-12-21 22:17."""
import json, time
from concurrent.futures import ThreadPoolExecutor
import central_table_change_sample as m

HERE = m.HERE

def gen_starters():
    out = []
    def gen(unused, diffs_left, pairs):
        if not unused:
            out.append(tuple(pairs)); return
        a = min(unused)
        for b in sorted(unused - {a}):
            d = min((b - a) % 17, (a - b) % 17)
            if d in diffs_left:
                gen(unused - {a, b}, diffs_left - {d}, pairs + [(a, b)])
    gen(set(range(1, 17)), set(range(1, 9)), [])
    return out

STARTERS = gen_starters()
STARTER_EDGES = [{m.EIDX[tuple(sorted(p))] for p in s} for s in STARTERS]

def candidates(used_edges):
    return [(STARTERS[i], STARTER_EDGES[i]) for i in range(len(STARTERS))
            if not (STARTER_EDGES[i] & used_edges)]

def test_candidates(central, forbidden, used_edges):
    cands = candidates(used_edges)
    def run(c):
        pairs, es = c
        sols, nodes, dt, _ = m.solve_table(central, es, forbidden, cap=1)
        return {"matching": [list(p) for p in pairs], "found": bool(sols),
                "table": sols[0] if sols else None, "nodes": nodes,
                "seconds": round(dt, 3)}
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, cands))
    return res

def main():
    assert len(STARTERS) == 3857
    cfg = json.load(open(f"{HERE}/central_six_configs.json"))[0]
    miss = [m.missing_edges(t) for t in cfg["tables"]]
    central = set.intersection(*miss)
    neigh = [x - central for x in miss]
    sample = json.load(open(f"{HERE}/central_table_change_sample.json"))
    alts = []
    for r in sample["results"]:
        for a in r["alternative_tables"]:
            alts.append((r, a))
    out = {"config": 0, "alternatives": []}
    t0 = time.time()
    for r, alt in alts:
        kept = r["fixed"] + [r["rechoose"]]
        forbidden = set(alt)
        for i in r["fixed"]:
            forbidden.update(cfg["tables"][i])
        used = set(central)
        for i in kept:
            used |= neigh[i]
        fifth = test_candidates(central, forbidden, used)
        hits = [x for x in fifth if x["found"]]
        entry = {"rechoose": r["rechoose"], "omit": r["omit"], "fixed": r["fixed"],
                 "alternative_table": alt, "fifth_candidates": len(fifth),
                 "fifth_found": hits,
                 "fifth_nodes_median": sorted(x["nodes"] for x in fifth)[len(fifth) // 2],
                 "fifth_nodes_max": max(x["nodes"] for x in fifth)}
        # verificar tablas de quinto desde definiciones
        for h in hits:
            es = {m.EIDX[tuple(sorted(p))] for p in h["matching"]}
            m.verify_table(h["table"], central, es, forbidden)
            forb6 = forbidden | set(h["table"])
            sixth = test_candidates(central, forb6, used | es)
            h["sixth_candidates"] = len(sixth)
            h["sixth_found"] = [x for x in sixth if x["found"]]
            for h6 in h["sixth_found"]:
                es6 = {m.EIDX[tuple(sorted(p))] for p in h6["matching"]}
                m.verify_table(h6["table"], central, es6, forb6)
        out["alternatives"].append(entry)
        print("alt rechoose", r["rechoose"], "omit", r["omit"],
              "fifth", len(hits), "/", len(fifth),
              "sixth", [len(h.get("sixth_found", [])) for h in hits], flush=True)
    out["wall_seconds"] = round(time.time() - t0, 2)
    json.dump(out, open(f"{HERE}/central_table_change_extend.json", "w"), indent=1)
    print("wall", out["wall_seconds"])

if __name__ == "__main__":
    main()
