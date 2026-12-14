# Architecture Overview

```mermaid
flowchart LR
    Data[Nodes & Temporal Edges] --> Store[Adjacency Property Store]
    Store --> ER[Jaro-Winkler Entity Resolution]
    Store --> BiBFS[Bidirectional Temporal BFS]
    Store --> PPR[Personalized PageRank]
```
