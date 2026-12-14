"""Benchmark GraphLoom bidirectional BFS and Personalized PageRank."""
import time

from graphloom import TemporalGraph


def main() -> None:
    g = TemporalGraph()
    n = 2000
    for i in range(n):
        g.add_edge(f"n{i}", f"n{(i + 1) % n}", "NEXT", valid_from=0, valid_to=100)
        g.add_edge(f"n{i}", f"n{(i * 7 + 3) % n}", "JUMP", valid_from=0, valid_to=100)

    t0 = time.perf_counter()
    path = g.shortest_path("n0", "n1500", as_of=50)
    t1 = time.perf_counter()
    ranks = g.personalized_pagerank(["n0", "n1"], as_of=50, iterations=20)
    t2 = time.perf_counter()
    print(f"Graph {n} nodes / {n*2} edges | Bi-BFS path len={len(path or [])} in {(t1-t0)*1000:.2f} ms | PPR (20 iters) in {(t2-t1)*1000:.2f} ms (top={next(iter(ranks))})")


if __name__ == "__main__":
    main()
