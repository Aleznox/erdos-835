"""Reconstruir y reverificar las configuraciones central+6 nuevas de la
configuracion 3 (corrida 2026-12-21 22:57) y probar extension a septimo
vecino con DLX cap 1 exhaustivo en negativos. Definiciones desde cero via
central_table_change_sample / central_table_change_extend."""
import json, time
import central_table_change_sample as m
import central_table_change_extend as e

HERE = m.HERE
assert len(e.STARTERS) == 3857
starter_index = {frozenset(es): i for i, es in enumerate(e.STARTER_EDGES)}

cfg = json.load(open(f"{HERE}/central_six_configs_cfg3_new.json"))["configs"][0]
miss = [m.missing_edges(t) for t in cfg["tables"]]
central = set.intersection(*miss)
neigh = [x - central for x in miss]
central_idx = starter_index[frozenset(central)]
assert central_idx == cfg["central"], (central_idx, cfg["central"])
assert [starter_index[frozenset(n)] for n in neigh] == cfg["neighbours"]

ext = json.load(open(f"{HERE}/central_table_change_cfg4_extend.json"))
new_configs = []
for a in ext["alternatives"]:
    for h in a["fifth_found"]:
        for h6 in h.get("sixth_found", []):
            tables = []
            idxs = []
            for i in a["fixed"]:
                idxs.append(cfg["neighbours"][i]); tables.append(sorted(cfg["tables"][i]))
            idxs.append(cfg["neighbours"][a["rechoose"]]); tables.append(sorted(a["alternative_table"]))
            for hit in (h, h6):
                es = {m.EIDX[tuple(sorted(p))] for p in hit["matching"]}
                idxs.append(starter_index[frozenset(es)])
                tables.append(sorted(hit["table"]))
            # reverificacion completa desde definiciones
            allmiss = [m.missing_edges(t) for t in tables]
            cen = set.intersection(*allmiss)
            assert cen == central
            used = set()
            for t, mm in zip(tables, allmiss):
                m.verify_table(t, central, mm - central, used)
                used.update(t)
            assert len(used) == 240
            pairs = sorted(zip(idxs, tables))
            new_configs.append({
                "central": central_idx,
                "neighbours": [p[0] for p in pairs],
                "tables": [p[1] for p in pairs],
                "from_config": 4, "rechoose": a["rechoose"], "omit": a["omit"],
                "fixed": a["fixed"],
            })
            print("NEW", central_idx, [p[0] for p in pairs], flush=True)

# deduplicar por (vecinos, tablas)
seen = set(); uniq = []
for c in new_configs:
    key = (tuple(c["neighbours"]), tuple(tuple(t) for t in c["tables"]))
    if key not in seen:
        seen.add(key); uniq.append(c)
print("unique new configs:", len(uniq))
orig = (tuple(sorted(cfg["neighbours"])),
        tuple(tuple(sorted(t)) for _, t in sorted(zip(cfg["neighbours"], cfg["tables"]))))
for c in uniq:
    key = (tuple(c["neighbours"]), tuple(tuple(t) for t in c["tables"]))
    print("equals original?", key == orig,
          "shared neighbours:", sorted(set(c["neighbours"]) & set(cfg["neighbours"])))

# extension a septimo vecino
t0 = time.time()
for c in uniq:
    forbidden = set()
    for t in c["tables"]:
        forbidden.update(t)
    used = set(central)
    for n in c["neighbours"]:
        used |= e.STARTER_EDGES[n]
    seventh = e.test_candidates(central, forbidden, used)
    hits = []
    for x in seventh:
        if x["found"]:
            es = {m.EIDX[tuple(sorted(p))] for p in x["matching"]}
            m.verify_table(x["table"], central, es, forbidden)
            hits.append({"neighbour": starter_index[frozenset(es)], "table": x["table"]})
    c["seventh_candidates"] = len(seventh)
    c["seventh_found"] = hits
    print("seventh", c["neighbours"], len(hits), "/", len(seventh), flush=True)

out = {"wall_seconds": round(time.time() - t0, 2), "configs": uniq}
json.dump(out, open(f"{HERE}/central_six_configs_cfg4_new.json", "w"), indent=1)
print(json.dumps({"wall_seconds": out["wall_seconds"],
                  "seventh": [(c["seventh_candidates"], len(c["seventh_found"])) for c in uniq]}))
