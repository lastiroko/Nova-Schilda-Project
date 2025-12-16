"""
Unit tests for F4: Network Resilience

Tests bridge detection using Tarjan's algorithm across all test datasets.
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file
from features.F4 import find_bridges, analyze_resilience


class TestF4Resilience(unittest.TestCase):
    """Test cases for F4 resilience analysis"""

    def setUp(self):
        """Helper to load files safely"""
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')

    def load_graph(self, filename):
        """Helper to load graph from data directory"""
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            self.skipTest(f"{filename} not found")
        return load_graph_from_json_file(filepath)

    def test_resilience_network_linear_chain(self):
        """
        Test resilience_network.json (Linear Chain).
        Structure: HUB -> CHARGE -> A1 -> A2 ...
        Every edge is a bridge. Resilience should be 0%.
        """
        graph = self.load_graph("resilience_network.json")
        result = analyze_resilience(graph)
        
        # All edges in a linear chain are bridges
        self.assertEqual(result['bridge_count'], result['total_edges'])
        self.assertEqual(result['resilience_score'], 0.0)

    def test_simple_network(self):
        """
        Test simple_network.json.
        Usually contains some cycles (redundancy) and some spurs.
        """
        graph = self.load_graph("simple_network.json")
        result = analyze_resilience(graph)
        
        # Expecting successful analysis
        self.assertTrue(result['success'])
        # It's not a perfect line, so score > 0
        self.assertGreater(result['resilience_score'], 0.0)

    def test_disconnected_network(self):
        """
        Test disconnected_network.json.
        Contains two separate islands. Tarjan's must handle non-connected graphs
        by restarting DFS for unvisited nodes.
        """
        graph = self.load_graph("disconnected_network.json")
        result = analyze_resilience(graph)
        
        self.assertTrue(result['success'])
        # Bridges can exist inside the separate components
        self.assertIsInstance(result['bridges'], list)

    def test_medium_network(self):
        """
        Test medium_network.json.
        Likely has more cycles/redundancy than the simple networks.
        """
        graph = self.load_graph("medium_network.json")
        result = analyze_resilience(graph)
        
        self.assertTrue(result['success'])
        # Just ensure it runs and produces a valid score
        self.assertTrue(0 <= result['resilience_score'] <= 100)

    def test_bottleneck_network(self):
        """
        Test bottleneck_network.json.
        (Note: F4 detects topological bridges, not capacity bottlenecks.
        An edge can be a bridge even if it has high capacity, and vice versa.)
        """
        graph = self.load_graph("bottleneck_network.json")
        result = analyze_resilience(graph)
        self.assertTrue(result['success'])

    def test_manual_cycle_robustness(self):
        """Test a perfect cycle (Triangle). Should have 0 bridges."""
        g = Graph()
        g.add_node("A", "distributor")
        g.add_node("B", "delivery")
        g.add_node("C", "delivery")
        
        g.add_edge("A", "B", bidirectional=True)
        g.add_edge("B", "C", bidirectional=True)
        g.add_edge("C", "A", bidirectional=True)
        
        bridges = find_bridges(g)
        self.assertEqual(len(bridges), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)