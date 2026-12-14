# graphloom

Temporal knowledge graph engine with entity resolution, personalized PageRank, and subgraph queries.

## Problem Statement

Enterprise knowledge graphs lose historical context when edges are overwritten, and duplicate entity mentions fragment graph traversals without automated entity resolution.

## Why This Project Exists

`graphloom` provides an in-memory temporal property graph with `[valid_from, valid_to)` edge intervals, bidirectional shortest-path search, Personalized PageRank, and Jaro-Winkler entity deduplication with zero external dependencies.

## Key Features

- **Temporal Property Graph**: Filter neighbors, shortest paths, and PageRank at any point in time (`as_of`).
- **Bidirectional BFS**: Fast shortest-path search meeting in the middle.
- **Personalized PageRank**: Seed-weighted random walk with dangling-node teleportation.
- **Entity Resolution**: Idempotent Jaro-Winkler merge redirecting incoming and outgoing edges.

## Architecture Diagram

```mermaid
flowchart LR
    Data[Nodes & Temporal Edges] --> Store[Adjacency Property Store]
    Store --> ER[Jaro-Winkler Entity Resolution]
    Store --> BiBFS[Bidirectional Temporal BFS]
    Store --> PPR[Personalized PageRank]
```

## How It Works Internally

`TemporalGraph` stores outgoing and incoming adjacency lists of `TemporalEdge` objects carrying half-open `[valid_from, valid_to)` intervals. `merge_duplicate_entities()` computes pairwise Jaro-Winkler similarity on node names and rewires edges to canonical IDs.

## Technology Stack

- Python 3.12+ (zero external runtime dependencies)

## Quick Start

```bash
PYTHONPATH=src python -m graphloom.cli demo
```

## Installation

```bash
pip install -e .
```

## Configuration

See [`.env.example`](.env.example).

## Usage Examples

```python
from graphloom import TemporalGraph

g = TemporalGraph()
g.add_edge("A", "B", "CALLS", valid_from=10, valid_to=20)
print(g.shortest_path("A", "B", as_of=15))
```

## API Reference

- `TemporalGraph.add_node(node_id, label="Entity", **properties)`
- `TemporalGraph.add_edge(src, dst, rel, valid_from=0.0, valid_to=inf, weight=1.0)`
- `TemporalGraph.shortest_path(start, goal, as_of=None)`
- `TemporalGraph.personalized_pagerank(seeds, as_of=None, alpha=0.85, iterations=30)`
- `merge_duplicate_entities(graph, name_key="name", threshold=0.88)`

## Testing Instructions

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Performance Benchmarks

Measured locally on Python 3.12 (`benchmarks/bench_graphloom.py`, 2,000 nodes / 4,000 edges):

- **Bidirectional BFS shortest path (length 13)**: `0.12 ms`
- **Personalized PageRank (20 iterations)**: `17.66 ms`

## Design Decisions & Engineering Trade-offs

- **Half-open temporal intervals** ([ADR 0001](docs/adr/0001-temporal-edges.md)): Avoids snapshot duplication while supporting exact point-in-time traversals.

## Known Limitations

- In-memory adjacency lists; disk-backed CSR persistence is planned.

## Roadmap

- Cypher-subset query parser
- GraphML / RDF exporter

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
