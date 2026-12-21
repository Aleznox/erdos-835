"""Reverifica un modelo SAT de sat_pairwise.py desde las definiciones.

Uso: block2_verify.py caso salida_solver.txt
casos fixed (pair/six/all105/triangle_*): reconstruye matchings según meta
(witness o starter_idx) y comprueba tablas + disjunción/saturación.
caso any105: comprueba starters, partición, 105 tablas e incidencias.
"""
import json, sys
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent
REPO = Path.home() / "workspace/projects/erdos-835"
sys.path.insert(0, str(REPO))
from starters import starters
from sat_pairwise import TRIPLES, EDGES17, MEDGES, OID, orbit_key, \
    witness_matchings


def read_model(path):
    model = set()
    for line in Path(path).read_text().splitlines():
        if line.startswith("v"):
            model.update(int(x) for x in line[1:].split() if int(x) > 0)
    assert model, "sin modelo"
    return model


def check_tables(matchings, pairs, tables, mode):
    for p in pairs:
        forb = matchings[p[0]] | matchings[p[1]]
        assert len(tables[p]) == 40, p
        assert Counter(e for t in tables[p]
                       for e in combinations(t, 2)) == \
            Counter(set(EDGES17) - forb), p
        assert Counter(OID[orbit_key(t)] for t in tables[p]) == \
            Counter(range(40)), p
    for p, q in combinations(pairs, 2):
        if set(p) & set(q):
            assert set(tables[p]).isdisjoint(tables[q]), (p, q)
    if mode == "incidence":
        for i in sorted({i for p in pairs for i in p}):
            hits = Counter(t for p in pairs if i in p for t in tables[p])
            permitted = {t for t in TRIPLES
                         if not any(e in matchings[i]
                                    for e in combinations(t, 2))}
            assert set(hits) == permitted and \
                all(v == 1 for v in hits.values()), i


if __name__ == "__main__":
    case, out = sys.argv[1], sys.argv[2]
    meta = json.loads((HERE / f"sat_{case}.meta.json").read_text())
    model = read_model(out)
    pairs = [tuple(p) for p in meta["pairs"]]
    tables = {p: [] for p in pairs}
    for key, v in meta["x"].items():
        if v in model:
            pk, tk = key.split("|")
            p = tuple(map(int, pk.split(",")))
            tables[p].append(tuple(map(int, tk.split(","))))
    if meta["kind"] == "fixed":
        if "starter_idx" in meta:
            S = starters(17)
            matchings = [set(S[i]) for i in meta["starter_idx"]]
        else:
            matchings = witness_matchings()
        check_tables(matchings, pairs, tables, meta["mode"])
        print(f"{case}: modelo verificado, {len(pairs)} tablas, "
              f"modo {meta['mode']}")
    else:
        matchings = [set() for _ in range(15)]
        for key, v in meta["z"].items():
            if v in model:
                ik, ek = key.split("|")
                matchings[int(ik)].add(tuple(map(int, ek.split(","))))
        dist = lambda e: min(e[1] - e[0], 17 - (e[1] - e[0]))
        for m in matchings:
            assert len(m) == 8
            assert {dist(e) for e in m} == set(range(1, 9))
            assert len({v for e in m for v in e}) == 16
        assert Counter(e for m in matchings for e in m) == Counter(MEDGES)
        check_tables(matchings, pairs, tables, "incidence")
        print(f"{case}: modelo verificado, 15 starters + 105 tablas + "
              f"8400 incidencias")
