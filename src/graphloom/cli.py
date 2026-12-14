"""CLI for GraphLoom."""
from __future__ import annotations

import argparse
import json
import sys

from .graph import TemporalGraph
from .resolve import merge_duplicate_entities


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="graphloom")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("health")
    sub.add_parser("demo")
    args = parser.parse_args(argv)
    if args.cmd == "health":
        print(json.dumps({"status": "ok", "service": "graphloom"}))
        return 0
    if args.cmd == "demo":
        g = TemporalGraph()
        g.add_node("u1", "Person", name="Alice Smith")
        g.add_node("u2", "Person", name="Alice Smyth")
        g.add_node("p1", "Service", name="AuthGateway")
        g.add_edge("u1", "p1", "OWNS", valid_from=2024, valid_to=2026)
        merges = merge_duplicate_entities(g)
        ranks = g.personalized_pagerank(["u1"], as_of=2025)
        print(json.dumps({"merges": merges, "pagerank_2025": {k: round(v, 4) for k, v in ranks.items()}}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
