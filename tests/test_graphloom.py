"""Tests for GraphLoom temporal queries, bidirectional BFS, PageRank, and entity resolution."""
import unittest

from graphloom import TemporalGraph, jaro_winkler, merge_duplicate_entities


class TestGraphLoom(unittest.TestCase):
    def test_temporal_shortest_path(self) -> None:
        g = TemporalGraph()
        g.add_edge("A", "B", "CALLS", valid_from=10, valid_to=20)
        g.add_edge("B", "C", "CALLS", valid_from=15, valid_to=25)
        self.assertIsNone(g.shortest_path("A", "C", as_of=12))
        self.assertEqual(g.shortest_path("A", "C", as_of=16), ["A", "B", "C"])
        self.assertIsNone(g.shortest_path("A", "C", as_of=21))

    def test_personalized_pagerank_sum_and_order(self) -> None:
        g = TemporalGraph()
        g.add_edge("seed", "n1", "LINKS")
        g.add_edge("n1", "n2", "LINKS")
        ranks = g.personalized_pagerank(["seed"], iterations=40)
        self.assertAlmostEqual(sum(ranks.values()), 1.0, places=4)
        self.assertGreater(ranks["seed"], ranks["n2"])

    def test_entity_resolution_idempotency(self) -> None:
        self.assertGreater(jaro_winkler("Katherine", "Catherine"), 0.85)
        g = TemporalGraph()
        g.add_node("e1", "Org", name="Acme Corporation")
        g.add_node("e2", "Org", name="Acme Corporaton")
        g.add_node("s1", "Repo", name="Core")
        g.add_edge("e2", "s1", "MAINTAINS")
        merges1 = merge_duplicate_entities(g, threshold=0.90)
        self.assertEqual(len(merges1), 1)
        self.assertIn("s1", g.neighbors("e1"))
        merges2 = merge_duplicate_entities(g, threshold=0.90)
        self.assertEqual(merges2, [])


if __name__ == "__main__":
    unittest.main()
