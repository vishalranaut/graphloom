"""Temporal property graph with point-in-time queries, bidirectional BFS, and Personalized PageRank."""
from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Node:
    node_id: str
    label: str
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class TemporalEdge:
    src: str
    dst: str
    rel: str
    valid_from: float = 0.0
    valid_to: float = float("inf")
    weight: float = 1.0

    def is_active(self, as_of: float | None) -> bool:
        if as_of is None:
            return True
        return self.valid_from <= as_of < self.valid_to


class TemporalGraph:
    """In-memory temporal property graph."""

    def __init__(self) -> None:
        self.nodes: dict[str, Node] = {}
        self._out: dict[str, list[TemporalEdge]] = defaultdict(list)
        self._in: dict[str, list[TemporalEdge]] = defaultdict(list)

    def add_node(self, node_id: str, label: str = "Entity", **properties: Any) -> Node:
        if node_id in self.nodes:
            self.nodes[node_id].properties.update(properties)
            return self.nodes[node_id]
        n = Node(node_id=node_id, label=label, properties=dict(properties))
        self.nodes[node_id] = n
        return n

    def add_edge(
        self,
        src: str,
        dst: str,
        rel: str,
        *,
        valid_from: float = 0.0,
        valid_to: float = float("inf"),
        weight: float = 1.0,
    ) -> TemporalEdge:
        if src not in self.nodes:
            self.add_node(src)
        if dst not in self.nodes:
            self.add_node(dst)
        edge = TemporalEdge(src, dst, rel, valid_from, valid_to, weight)
        self._out[src].append(edge)
        self._in[dst].append(edge)
        return edge

    def neighbors(self, node_id: str, *, as_of: float | None = None, rel: str | None = None) -> list[str]:
        return [
            e.dst
            for e in self._out.get(node_id, ())
            if e.is_active(as_of) and (rel is None or e.rel == rel)
        ]

    def shortest_path(self, start: str, goal: str, *, as_of: float | None = None) -> list[str] | None:
        """Bidirectional BFS shortest path active at `as_of`."""
        if start not in self.nodes or goal not in self.nodes:
            return None
        if start == goal:
            return [start]

        fwd_parent: dict[str, str | None] = {start: None}
        bwd_parent: dict[str, str | None] = {goal: None}
        fwd_q: deque[str] = deque([start])
        bwd_q: deque[str] = deque([goal])
        meet: str | None = None

        while fwd_q and bwd_q and meet is None:
            if len(fwd_q) <= len(bwd_q):
                for _ in range(len(fwd_q)):
                    u = fwd_q.popleft()
                    for e in self._out.get(u, ()):
                        if not e.is_active(as_of) or e.dst in fwd_parent:
                            continue
                        fwd_parent[e.dst] = u
                        if e.dst in bwd_parent:
                            meet = e.dst
                            break
                        fwd_q.append(e.dst)
                    if meet:
                        break
            else:
                for _ in range(len(bwd_q)):
                    v = bwd_q.popleft()
                    for e in self._in.get(v, ()):
                        if not e.is_active(as_of) or e.src in bwd_parent:
                            continue
                        bwd_parent[e.src] = v
                        if e.src in fwd_parent:
                            meet = e.src
                            break
                        bwd_q.append(e.src)
                    if meet:
                        break

        if meet is None:
            return None
        left: list[str] = []
        cur: str | None = meet
        while cur is not None:
            left.append(cur)
            cur = fwd_parent[cur]
        left.reverse()
        cur = bwd_parent[meet]
        while cur is not None:
            left.append(cur)
            cur = bwd_parent[cur]
        return left

    def personalized_pagerank(
        self,
        seeds: list[str],
        *,
        as_of: float | None = None,
        alpha: float = 0.85,
        iterations: int = 30,
    ) -> dict[str, float]:
        if not self.nodes or not seeds:
            return {}
        n_set = set(self.nodes.keys())
        valid_seeds = [s for s in seeds if s in n_set]
        if not valid_seeds:
            return {}
        teleport = {s: 1.0 / len(valid_seeds) for s in valid_seeds}
        ranks = {nid: teleport.get(nid, 0.0) for nid in self.nodes}

        active_out = {
            nid: [e.dst for e in self._out.get(nid, ()) if e.is_active(as_of)]
            for nid in self.nodes
        }

        for _ in range(iterations):
            new_ranks = {nid: (1.0 - alpha) * teleport.get(nid, 0.0) for nid in self.nodes}
            dangling = 0.0
            for u, r in ranks.items():
                outs = active_out[u]
                if not outs:
                    dangling += r
                else:
                    share = alpha * r / len(outs)
                    for v in outs:
                        new_ranks[v] += share
            if dangling > 0:
                for s, w in teleport.items():
                    new_ranks[s] += alpha * dangling * w
            ranks = new_ranks

        return dict(sorted(ranks.items(), key=lambda x: x[1], reverse=True))
