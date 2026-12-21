"""Enumerate partition orbits under permutations/flips of seven leaf pairs.

A partition of the 16 roles consists of two fixed anchors (special and
exceptional) plus seven unordered pairs of ordinary positions. Encode each
class as a vertex and each geometric pair as an undirected multigraph edge.
Vertex anchors distinguish the two fixed roles. Canonical graph states are
generated incrementally, with pruning against the four allowed block shapes.
"""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement, permutations
from math import factorial, prod

import moment_two_stars_coupling as coupling


def canonical_graph(anchors, edges):
    n = len(anchors)
    adjacency = [[0] * n for _ in range(n)]
    for a, b in edges:
        if a > b:
            a, b = b, a
        adjacency[a][b] += 1
        if a != b:
            adjacency[b][a] += 1

    seen = set()
    components = []
    for root in range(n):
        if root in seen:
            continue
        seen.add(root)
        stack, vertices = [root], []
        while stack:
            v = stack.pop()
            vertices.append(v)
            for w in range(n):
                if w == v:
                    continue
                edge = adjacency[min(v, w)][max(v, w)]
                if edge and w not in seen:
                    seen.add(w)
                    stack.append(w)
        m = len(vertices)
        local_adj = [[adjacency[min(vertices[i], vertices[j])]
                      [max(vertices[i], vertices[j])]
                      for j in range(m)] for i in range(m)]
        local_anchors = tuple(anchors[v] for v in vertices)

        def normalize(values):
            labels = {value: i for i, value in enumerate(sorted(set(values)))}
            return tuple(labels[value] for value in values)

        def refine(colors):
            while True:
                signatures = []
                for i in range(m):
                    neighbors = tuple(sorted(
                        (colors[j], local_adj[i][j])
                        for j in range(m) if j != i and local_adj[i][j]
                    ))
                    signatures.append((colors[i], local_anchors[i],
                                       local_adj[i][i], neighbors))
                new_colors = normalize(signatures)
                same_partition = all(
                    (colors[i] == colors[j]) == (new_colors[i] == new_colors[j])
                    for i in range(m) for j in range(m)
                )
                if same_partition:
                    return new_colors
                colors = new_colors

        cache = {}

        def search(colors):
            colors = refine(colors)
            if colors in cache:
                return cache[colors]
            cells = defaultdict(list)
            for i, color in enumerate(colors):
                cells[color].append(i)
            tied = [vertices for vertices in cells.values() if len(vertices) > 1]
            if not tied:
                order = sorted(range(m), key=lambda i: colors[i])
                code = (
                    tuple(local_anchors[i] for i in order),
                    tuple(local_adj[order[i]][order[j]]
                          for i in range(m) for j in range(i, m)),
                )
            else:
                cell = min(tied, key=lambda vs: (len(vs), colors[vs[0]]))
                code = min(search(normalize(tuple(
                    (colors[i], i == chosen) for i in range(m)
                ))) for chosen in cell)
            cache[colors] = code
            return code

        initial = normalize(tuple((local_anchors[i], local_adj[i][i])
                                  for i in range(m)))
        components.append(search(initial))
    return tuple(sorted(components))


def block_sizes(anchors, edges):
    degree = [anchor.bit_count() for anchor in anchors]
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1
    return tuple(sorted(degree, reverse=True))


def graph_automorphism_count(anchors, edges):
    n = len(anchors)
    adjacency = [[0] * n for _ in range(n)]
    parallel = Counter()
    for a, b in edges:
        if a > b:
            a, b = b, a
        adjacency[a][b] += 1
        if a != b:
            adjacency[b][a] += 1
        parallel[(a, b)] += 1
    seen, component_data = set(), []
    for root in range(n):
        if root in seen:
            continue
        seen.add(root)
        stack, vertices = [root], []
        while stack:
            v = stack.pop()
            vertices.append(v)
            for w in range(n):
                if w == v:
                    continue
                if adjacency[min(v, w)][max(v, w)] and w not in seen:
                    seen.add(w)
                    stack.append(w)
        m = len(vertices)
        local_adj = [[adjacency[min(vertices[i], vertices[j])]
                      [max(vertices[i], vertices[j])]
                      for j in range(m)] for i in range(m)]
        local_anchors = tuple(anchors[v] for v in vertices)
        signatures = []
        for i in range(m):
            signatures.append((local_anchors[i], local_adj[i][i],
                               sum(local_adj[i]) + local_adj[i][i],
                               tuple(sorted(local_adj[i][j] for j in range(m)
                                            if j != i and local_adj[i][j]))))
        candidate_cells = defaultdict(list)
        for i, signature in enumerate(signatures):
            candidate_cells[signature].append(i)
        cells = list(candidate_cells.values())
        aut = 0
        choices = [tuple(permutations(cell)) for cell in cells]
        # A graph automorphism can only map vertices within equal signatures.
        from itertools import product
        for image_orders in product(*choices):
            mapping = list(range(m))
            for cell, images in zip(cells, image_orders):
                for source, image in zip(cell, images):
                    mapping[source] = image
            if all(local_adj[i][j] == local_adj[mapping[i]][mapping[j]]
                   for i in range(m) for j in range(m)):
                aut += 1
        local_edges = tuple((i, j)
                            for i in range(m) for j in range(i, m)
                            for _ in range(local_adj[i][j]))
        component_data.append((canonical_graph(local_anchors, local_edges), aut))
    counts = Counter(code for code, _ in component_data)
    internal_product = 1
    for _, aut in component_data:
        internal_product *= aut
    component_permutations = prod(factorial(count) for count in counts.values())
    parallel_permutations = prod(factorial(count) for count in parallel.values())
    return internal_product * component_permutations * parallel_permutations


def orbit_size(anchors, edges):
    automorphisms = graph_automorphism_count(anchors, edges)
    loops = sum(a == b for a, b in edges)
    stabilizer = automorphisms * (2 ** loops)
    group_size = 5040 * 128
    assert group_size % stabilizer == 0
    return group_size // stabilizer


def can_extend(anchors, edges, target_sizes, depth):
    current = block_sizes(anchors, edges)
    if len(current) > len(target_sizes):
        return False
    if any(size > target_sizes[i] for i, size in enumerate(current)):
        return False
    remaining = 7 - depth
    deficit = sum(target_sizes) - sum(current)
    return deficit == 2 * remaining


def enumerate_shape(shape):
    target = tuple(sorted(shape, reverse=True))
    final = {}
    for initial_anchors in ((3,), (1, 2)):
        current = {canonical_graph(initial_anchors, ()): (initial_anchors, ())}
        for depth in range(1, 8):
            next_states = {}
            for anchors, edges in current.values():
                n = len(anchors)
                for a, b in combinations_with_replacement(range(n + 2), 2):
                    largest = max(a, b)
                    new_count = max(0, largest - n + 1)
                    if new_count > 2:
                        continue
                    if new_count == 2 and (a, b) != (n, n + 1):
                        continue
                    if new_count == 1 and n not in (a, b):
                        continue
                    new_anchors = anchors + (0,) * new_count
                    new_edges = edges + ((a, b),)
                    if not can_extend(new_anchors, new_edges, target, depth):
                        continue
                    code = canonical_graph(new_anchors, new_edges)
                    next_states.setdefault(code, (new_anchors, new_edges))
            current = next_states
        for code, state in current.items():
            if block_sizes(*state) == target:
                final[code] = state
    return final


def main():
    counts = {}
    for shape in coupling.SHAPES:
        representatives = enumerate_shape(shape)
        counts[shape] = len(representatives)
        raw_count = factorial(16)
        for size, multiplicity in Counter(shape).items():
            raw_count //= factorial(size) ** multiplicity * factorial(multiplicity)
        orbit_total = sum(orbit_size(*state) for state in representatives.values())
        assert orbit_total == raw_count
        print("shape", shape, "partition orbits", len(representatives),
              "orbit-size sum", orbit_total)
    print("total partition orbits", sum(counts.values()))


if __name__ == "__main__":
    main()
