"""Bloque 2: codificación SAT exact-one con AMO pairwise, sin auxiliares.

Cada grupo exact-one de tamaño n se codifica como 1 cláusula larga
(at-least-one) + n(n-1)/2 binarias (at-most-one pairwise). Los grupos de
los modelos de 105 pares tienen tamaño <= 17, así que no hacen falta los
auxiliares del contador secuencial que usan all105_sat.py /
all105_edge_sat.py (972k/459k auxiliares). Salida DIMACS + JSON con el
mapa de variables para reverificar cualquier modelo desde definiciones.

Casos: pair | six | all105 (witness fijo) | triangle i j k |
       any105 (starters libres, variables de arista z + tablas x,
       orden lexicográfico y normalización por multiplicadores como en
       all105_edge_sat.py)
"""
import json, sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

REPO = Path.home() / "workspace/projects/erdos-835"
sys.path.insert(0, str(REPO))
from starters import starters

TRIPLES = list(combinations(range(17), 3))
EDGES17 = list(combinations(range(17), 2))
MEDGES = list(combinations(range(1, 17), 2))
MEDGE_SET = set(MEDGES)


def orbit_key(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)


ORBITS = sorted({orbit_key(t) for t in TRIPLES})
OID = {k: i for i, k in enumerate(ORBITS)}
assert len(ORBITS) == 40


class CNF:
    def __init__(self):
        self.nvars = 0
        self.clauses = []
        self.groups = 0
        self.max_group = 0
        self.group_hist = defaultdict(int)
        self.exact_groups = []

    def fresh(self):
        self.nvars += 1
        return self.nvars

    def clause(self, lits):
        self.clauses.append(list(lits))

    def amo(self, lits):
        for a, b in combinations(lits, 2):
            self.clauses.append([-a, -b])

    def exactly_one(self, lits):
        lits = list(lits)
        assert lits
        self.groups += 1
        self.max_group = max(self.max_group, len(lits))
        self.group_hist[len(lits)] += 1
        self.exact_groups.append(list(lits))
        self.clause(lits)
        self.amo(lits)

    def at_most_one(self, lits):
        lits = list(lits)
        self.groups += 1
        self.max_group = max(self.max_group, len(lits))
        self.group_hist[len(lits)] += 1
        self.amo(lits)

    def stats(self):
        return {"vars": self.nvars, "clauses": len(self.clauses),
                "groups": self.groups, "max_group": self.max_group,
                "group_hist": dict(sorted(self.group_hist.items())),
                "binary": sum(1 for c in self.clauses if len(c) == 2),
                "long": sum(1 for c in self.clauses if len(c) > 2),
                "max_clause": max(len(c) for c in self.clauses)}

    def write_dimacs(self, path):
        with open(path, "w") as f:
            f.write(f"p cnf {self.nvars} {len(self.clauses)}\n")
            for c in self.clauses:
                f.write(" ".join(map(str, c)) + " 0\n")


def fixed_tables_cnf(matchings, pairs, mode):
    """Tablas para matchings fijos. mode: none|disjoint|incidence."""
    cnf = CNF()
    var = {}
    for p in pairs:
        forb = matchings[p[0]] | matchings[p[1]]
        for t in TRIPLES:
            if any(e in forb for e in combinations(t, 2)):
                continue
            var[p, t] = cnf.fresh()
    for p in pairs:
        forb = matchings[p[0]] | matchings[p[1]]
        by_edge, by_orbit = defaultdict(list), defaultdict(list)
        for t in TRIPLES:
            v = var.get((p, t))
            if v is None:
                continue
            for e in combinations(t, 2):
                by_edge[e].append(v)
            by_orbit[OID[orbit_key(t)]].append(v)
        for e in EDGES17:
            if e not in forb:
                cnf.exactly_one(by_edge[e])
        for o in range(40):
            cnf.exactly_one(by_orbit[o])
    if mode == "disjoint":
        for i in sorted({i for p in pairs for i in p}):
            inc = [p for p in pairs if i in p]
            if len(inc) < 2:
                continue
            for t in TRIPLES:
                vs = [var[p, t] for p in inc if (p, t) in var]
                if len(vs) >= 2:
                    cnf.at_most_one(vs)
    elif mode == "incidence":
        for i in sorted({i for p in pairs for i in p}):
            inc = [p for p in pairs if i in p]
            for t in TRIPLES:
                if any(e in matchings[i] for e in combinations(t, 2)):
                    continue
                cnf.exactly_one([var[p, t] for p in inc if (p, t) in var])
    elif mode != "none":
        raise ValueError(mode)
    meta = {"kind": "fixed", "mode": mode,
            "pairs": [list(p) for p in pairs],
            "x": {f"{p[0]},{p[1]}|{t[0]},{t[1]},{t[2]}": v
                  for (p, t), v in var.items()}}
    return cnf, meta


def any105_cnf():
    """Réplica de all105_edge_sat.py con AMO pairwise en vez de seqcounter."""
    cnf = CNF()
    dist = {e: min(e[1] - e[0], 17 - (e[1] - e[0])) for e in MEDGES}
    z = {(i, e): cnf.fresh() for i in range(15) for e in MEDGES}
    pairs = list(combinations(range(15), 2))
    x = {(p, t): cnf.fresh() for p in pairs for t in TRIPLES}
    diff = {(i, e): cnf.fresh() for i in range(14) for e in MEDGES}
    mul_diff = {(h, e): cnf.fresh() for h in range(2, 17) for e in MEDGES}

    def scaled(e, h):
        return tuple(sorted((h * e[0] % 17, h * e[1] % 17)))

    for i in range(15):
        for d in range(1, 9):
            cnf.exactly_one([z[i, e] for e in MEDGES if dist[e] == d])
        for v in range(1, 17):
            cnf.at_most_one([z[i, e] for e in MEDGES if v in e])
    for e in MEDGES:
        cnf.exactly_one([z[i, e] for i in range(15)])
    # Orden lexicográfico entre etiquetas + normalización por multiplicador
    for i in range(14):
        for e in MEDGES:
            a, b, d = z[i, e], z[i + 1, e], diff[i, e]
            for c in ([-a, -b, -d], [a, b, -d], [-a, b, d], [a, -b, d]):
                cnf.clause(c)
        for r, e in enumerate(MEDGES):
            cnf.clause([-z[i, e], z[i + 1, e]] +
                       [diff[i, q] for q in MEDGES[:r]])
    for h in range(2, 17):
        for e in MEDGES:
            a, b, d = z[0, e], z[0, scaled(e, h)], mul_diff[h, e]
            for c in ([-a, -b, -d], [a, b, -d], [-a, b, d], [a, -b, d]):
                cnf.clause(c)
        for r, e in enumerate(MEDGES):
            cnf.clause([-z[0, e], z[0, scaled(e, h)]] +
                       [mul_diff[h, q] for q in MEDGES[:r]])
    x_edge, x_orbit, x_inc = defaultdict(list), defaultdict(list), \
        defaultdict(list)
    for (p, t), v in x.items():
        for e in combinations(t, 2):
            x_edge[p, e].append(v)
        x_orbit[p, OID[orbit_key(t)]].append(v)
        for i in p:
            x_inc[i, t].append(v)
    for i, j in pairs:
        p = (i, j)
        for e in EDGES17:
            group = list(x_edge[p, e])
            if e in MEDGE_SET:
                group.extend((z[i, e], z[j, e]))
            cnf.exactly_one(group)
    for p in pairs:
        for o in range(40):
            cnf.exactly_one(x_orbit[p, o])
    for i in range(15):
        for t in TRIPLES:
            group = list(x_inc[i, t])
            group.extend(z[i, e] for e in combinations(t, 2)
                         if e in MEDGE_SET)
            cnf.exactly_one(group)
    meta = {"kind": "any105", "pairs": [list(p) for p in pairs],
            "z": {f"{i}|{e[0]},{e[1]}": v for (i, e), v in z.items()},
            "x": {f"{p[0]},{p[1]}|{t[0]},{t[1]},{t[2]}": v
                  for (p, t), v in x.items()}}
    return cnf, meta


def witness_matchings():
    D = json.loads((REPO / "witness.json").read_text())
    return [set(map(tuple, m)) for m in D["edges"]]


if __name__ == "__main__":
    case = sys.argv[1]
    here = Path(__file__).parent
    if case == "pair":
        cnf, meta = fixed_tables_cnf(witness_matchings(), [(0, 1)], "none")
        name = "pair"
    elif case == "six":
        cnf, meta = fixed_tables_cnf(
            witness_matchings(), [(0, y) for y in range(1, 7)], "disjoint")
        name = "six"
    elif case == "all105":
        cnf, meta = fixed_tables_cnf(
            witness_matchings(), list(combinations(range(15), 2)),
            "incidence")
        name = "all105"
    elif case == "triangle":
        idx = tuple(int(a) for a in sys.argv[2:5])
        S = starters(17)
        M = [set(S[i]) for i in idx]
        for a, b in combinations(M, 2):
            assert a.isdisjoint(b)
        cnf, meta = fixed_tables_cnf(M, [(0, 1), (0, 2), (1, 2)], "disjoint")
        meta["starter_idx"] = list(idx)
        name = "triangle_" + "_".join(map(str, idx))
    elif case == "any105":
        cnf, meta = any105_cnf()
        name = "any105"
    else:
        raise SystemExit(case)
    cnf.write_dimacs(here / f"sat_{name}.cnf")
    (here / f"sat_{name}.groups").write_text(
        "\n".join(" ".join(map(str, g)) for g in cnf.exact_groups) + "\n")
    (here / f"sat_{name}.meta.json").write_text(json.dumps(meta))
    print(name, json.dumps(cnf.stats()))
