# ADR 0001: Half-Open Temporal Intervals on Edges

## Status
Accepted

## Context
Knowledge graphs evolve over time; overwriting edges destroys historical state.

## Decision
Store half-open `[valid_from, valid_to)` intervals on every `TemporalEdge` and filter traversals at query time via `as_of`.

## Consequences
Enables exact point-in-time path and PageRank queries without duplicating graph snapshots.
