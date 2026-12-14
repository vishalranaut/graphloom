"""Entity resolution using Jaro-Winkler + token Jaccard similarity."""
from __future__ import annotations

from .graph import TemporalGraph


def jaro_winkler(s1: str, s2: str) -> float:
    a, b = s1.lower().strip(), s2.lower().strip()
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if la == 0 or lb == 0:
        return 0.0
    match_dist = max(0, max(la, lb) // 2 - 1)
    a_matches = [False] * la
    b_matches = [False] * lb
    matches = 0
    for i in range(la):
        lo = max(0, i - match_dist)
        hi = min(i + match_dist + 1, lb)
        for j in range(lo, hi):
            if not b_matches[j] and a[i] == b[j]:
                a_matches[i] = b_matches[j] = True
                matches += 1
                break
    if matches == 0:
        return 0.0
    k = 0
    transpositions = 0
    for i in range(la):
        if a_matches[i]:
            while not b_matches[k]:
                k += 1
            if a[i] != b[k]:
                transpositions += 1
            k += 1
    jaro = (matches / la + matches / lb + (matches - transpositions / 2.0) / matches) / 3.0
    prefix = 0
    for c1, c2 in zip(a, b):
        if c1 == c2 and prefix < 4:
            prefix += 1
        else:
            break
    return jaro + prefix * 0.1 * (1.0 - jaro)


def merge_duplicate_entities(
    graph: TemporalGraph, *, name_key: str = "name", threshold: float = 0.88
) -> list[tuple[str, str]]:
    """Find and merge near-duplicate nodes, redirecting edges to canonical IDs."""
    ids = sorted(graph.nodes.keys())
    merges: list[tuple[str, str]] = []
    merged_into: dict[str, str] = {}

    for i, id_a in enumerate(ids):
        if id_a in merged_into:
            continue
        name_a = str(graph.nodes[id_a].properties.get(name_key, ""))
        if not name_a:
            continue
        for id_b in ids[i + 1 :]:
            if id_b in merged_into:
                continue
            name_b = str(graph.nodes[id_b].properties.get(name_key, ""))
            if not name_b:
                continue
            if jaro_winkler(name_a, name_b) >= threshold:
                merged_into[id_b] = id_a
                merges.append((id_b, id_a))

    for dup, canon in merges:
        dup_node = graph.nodes.pop(dup, None)
        if dup_node:
            for k, v in dup_node.properties.items():
                graph.nodes[canon].properties.setdefault(k, v)
        for e in list(graph._out.pop(dup, [])):
            dst = merged_into.get(e.dst, e.dst)
            graph.add_edge(canon, dst, e.rel, valid_from=e.valid_from, valid_to=e.valid_to, weight=e.weight)
        for e in list(graph._in.pop(dup, [])):
            src = merged_into.get(e.src, e.src)
            graph.add_edge(src, canon, e.rel, valid_from=e.valid_from, valid_to=e.valid_to, weight=e.weight)
    return merges
