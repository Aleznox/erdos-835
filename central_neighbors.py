"""Bloque 2: descomposición central+vecinos (carril A).

Generaliza la exclusión de los seis pares del witness: dado un starter
central y vecinos dos a dos disjuntos en aristas (y disjuntos del
central), enumera TODAS las tablas de cada par (central, vecino) con
enumerate.c (compilado -march=native) y cuenta las elecciones de tablas
dos a dos disjuntas en ternas con la recursión de combine.py.

Uso:
  python3 central_neighbors.py witness6   # calibración: pares (0,y), y=1..6
  python3 central_neighbors.py greedy0    # central starter 0, vecinos greedy
  python3 central_neighbors.py seed835    # clique pseudoaleatorio, semilla 835
  python3 central_neighbors.py pair I J   # solo enumerar el par de starters I,J

Cada tabla enumerada se reverifica desde las definiciones (cobertura de
las 120 aristas fuera de ambos matchings y una terna por órbita).
Resultados JSON en central_<nombre>.json junto a este script.
"""
import json
import random
import subprocess
import sys
import time
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE if (HERE / "witness.json").exists() else \
    Path.home() / "workspace/projects/erdos-835"
sys.path.insert(0, str(REPO))
from starters import starters  # noqa: E402

TRIPLES = list(combinations(range(17), 3))
EDGES17 = list(combinations(range(17), 2))


def orbit_key(t):
    return min(tuple(sorted((x - a) % 17 for x in t)) for a in t)


ORBITS = sorted({orbit_key(t) for t in TRIPLES})
OID = {o: i for i, o in enumerate(ORBITS)}
assert len(ORBITS) == 40
TIDX = {t: i for i, t in enumerate(TRIPLES)}


def candidates(ma, mb):
    forb = ma | mb
    return [t for t in TRIPLES
            if not any(e in forb for e in combinations(t, 2))]


def verify_table(ma, mb, table):
    """table: lista de ternas. Desde las definiciones."""
    assert len(table) == 40
    assert Counter(e for t in table for e in combinations(t, 2)) == \
        Counter(set(EDGES17) - ma - mb)
    assert Counter(orbit_key(t) for t in table) == Counter(ORBITS)


def enumerate_pair(ma, mb, exe, timeout=900):
    """Devuelve (tablas como listas de índices de terna, nodos, segundos)."""
    cand = candidates(ma, mb)
    assert len(cand) == 456, len(cand)
    col = {e: i for i, e in enumerate(sorted(set(EDGES17) - ma - mb))}
    assert len(col) == 120
    lines = [str(len(cand))]
    for t in cand:
        cols = [col[e] for e in combinations(t, 2)] + [120 + OID[orbit_key(t)]]
        lines.append(" ".join(map(str, cols)))
    t0 = time.time()
    r = subprocess.run([str(exe)], input="\n".join(lines) + "\n",
                       capture_output=True, text=True, timeout=timeout)
    elapsed = time.time() - t0
    assert r.returncode == 0, r.stderr
    nodes, count = map(int, r.stderr.split())
    tables = []
    for line in r.stdout.splitlines():
        tris = [cand[int(j)] for j in line.split()]
        verify_table(ma, mb, tris)
        tables.append(sorted(TIDX[t] for t in tris))
    assert count == len(tables) == len({tuple(t) for t in tables})
    return tables, nodes, elapsed


def count_disjoint(families):
    """Elecciones de una tabla por familia, dos a dos disjuntas en ternas.
    Misma recursión por máscaras que combine.py; devuelve conteos por prefijo."""
    order = sorted(range(len(families)), key=lambda i: len(families[i]))
    fam = [families[i] for i in order]
    # allowed[i][j][row de i] = máscara de filas de j disjuntas de esa fila
    allowed = {}
    for i in range(len(fam)):
        for j in range(i + 1, len(fam)):
            inv = [0] * 680
            for k, row in enumerate(fam[j]):
                for t in row:
                    inv[t] |= 1 << k
            bad = []
            for row in fam[i]:
                mask = 0
                for t in row:
                    mask |= inv[t]
                bad.append(~mask)
            allowed[i, j] = bad

    def rec(ys, opt):
        if len(ys) == 1:
            return opt[0].bit_count()
        y, m, total = ys[0], opt[0], 0
        while m:
            i = (m & -m).bit_length() - 1
            m &= m - 1
            rest = []
            for k, z in enumerate(ys[1:], 1):
                opts = opt[k] & allowed[y, z][i]
                if not opts:
                    break
                rest.append(opts)
            else:
                total += rec(ys[1:], rest)
        return total

    prefixes = []
    for n in range(1, len(fam) + 1):
        full = [(1 << len(fam[i])) - 1 for i in range(n)]
        c = rec(list(range(n)), full)
        prefixes.append({"neighbours_in_order": [order[i] for i in range(n)],
                         "compatible": c})
        if c == 0:
            break
    return order, prefixes


def run(name, central, neighbours, exe):
    """central/neighbours: matchings como conjuntos de aristas."""
    for m in neighbours:
        assert central.isdisjoint(m)
    for a, b in combinations(neighbours, 2):
        assert a.isdisjoint(b)
    result = {"name": name, "pairs": []}
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(enumerate_pair, central, m, exe)
                   for m in neighbours]
        done = [f.result() for f in futures]
    families = []
    for k, (tables, nodes, elapsed) in enumerate(done):
        families.append(tables)
        result["pairs"].append({"neighbour": k, "tables": len(tables),
                                "nodes": nodes, "seconds": round(elapsed, 2)})
        print(name, "neighbour", k, "tables", len(tables),
              "nodes", nodes, "s", round(elapsed, 2), flush=True)
        (HERE / f"central_{name}_tables{k}.json").write_text(json.dumps(tables))
    order, prefixes = count_disjoint(families)
    result["order_by_family_size"] = order
    result["prefixes"] = prefixes
    (HERE / f"central_{name}.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result, indent=1))
    return result


def main():
    exe = HERE / "enumerate_native"
    if not exe.exists():
        subprocess.run(["cc", "-O3", "-march=native",
                        str(REPO / "enumerate.c"), "-o", str(exe)], check=True)
    mode = sys.argv[1]
    S = [set(m) for m in starters(17)]
    if mode == "witness6":
        D = json.loads((REPO / "witness.json").read_text())
        M = [set(map(tuple, m)) for m in D["edges"]]
        run("witness6", M[0], M[1:7], exe)
    elif mode == "greedy0":
        chosen = [0]
        for i, s in enumerate(S):
            if all(s.isdisjoint(S[j]) for j in chosen):
                chosen.append(i)
            if len(chosen) == 7:
                break
        print("central+neighbours starter indices:", chosen)
        run("greedy0", S[chosen[0]], [S[i] for i in chosen[1:]], exe)
    elif mode == "seed835":
        idx = list(range(len(S)))
        random.Random(835).shuffle(idx)
        chosen = []
        for i in idx:
            if all(S[i].isdisjoint(S[j]) for j in chosen):
                chosen.append(i)
            if len(chosen) == 7:
                break
        print("central+neighbours starter indices:", chosen)
        run("seed835", S[chosen[0]], [S[i] for i in chosen[1:]], exe)
    elif mode == "pair":
        i, j = int(sys.argv[2]), int(sys.argv[3])
        assert S[i].isdisjoint(S[j])
        tables, nodes, elapsed = enumerate_pair(S[i], S[j], exe)
        print(f"pair {i} {j}: tables {len(tables)} nodes {nodes} "
              f"s {elapsed:.2f}")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
