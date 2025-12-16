"""
Unit tests for F6: Communication Infrastructure (MST)

Tests the Minimum Spanning Tree calculation using Prim's Algorithm
across all available test datasets.
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file
from features.F6 import calculate_infrastructure_cost


class TestF6Infrastructure(unittest.TestCase):
    """Test cases for F6 MST calculation"""

    def setUp(self):
        """Helper to locate data directory"""
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')

    def load_graph(self, filename):
        """Helper to safely load graph"""
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            self.skipTest(f"{filename} not found")
        return load_graph_from_json_file(filepath)

    def test_simple_triangle_mst(self):
        """
        Test MST on a simple triangle (manual graph).
        Edges: A-B (10), A-C (5), B-C (20).
        MST should use A-C (5) and A-B (10). Total = 15.
        """
        g = Graph()
        g.add_node("A", "hub")
        g.add_node("B", "delivery")
        g.add_node("C", "delivery")
        
        g.add_edge("A", "B", energy=10, bidirectional=True)
        g.add_edge("A", "C", energy=5, bidirectional=True)
        g.add_edge("B", "C", energy=20, bidirectional=True)
        
        result = calculate_infrastructure_cost(g)
        
        self.assertTrue(result['success'])
        self.assertTrue(result['is_fully_connected'])
        self.assertEqual(result['total_cost'], 15)
        self.assertEqual(len(result['mst_edges']), 2)

    def test_network_json(self):
        """
        Test main network.json.
        Should be fully connected with a valid cost.
        """
        graph = self.load_graph("network.json")
        result = calculate_infrastructure_cost(graph)
        
        self.assertTrue(result['success'])
        self.assertTrue(result['is_fully_connected'])
        # Ensure we have N-1 edges for a connected graph of N nodes
        self.assertEqual(len(result['mst_edges']), graph.node_count() - 1)

    def test_disconnected_network(self):
        """
        Test disconnected_network.json.
        CRITICAL: Prim's algo cannot span a disconnected graph.
        Expectation: is_fully_connected = False.
        """
        graph = self.load_graph("disconnected_network.json")
        result = calculate_infrastructure_cost(graph)
        
        self.assertTrue(result['success'])
        self.assertFalse(result['is_fully_connected'])
        
        # Verify it successfully built a tree for at least ONE component
        self.assertGreater(len(result['mst_edges']), 0)
        self.assertLess(len(result['mst_edges']), graph.node_count() - 1)

    def test_resilience_network(self):
        """
        Test resilience_network.json (Linear Chain).
        In a line A-B-C, the MST is just the line itself.
        There are no cycles to optimize, so MST cost == Total Graph Weight.
        """
        graph = self.load_graph("resilience_network.json")
        result = calculate_infrastructure_cost(graph)
        
        self.assertTrue(result['success'])
        self.assertTrue(result['is_fully_connected'])
        
        # Calculate total weight of unique edges in graph
        total_graph_weight = 0
        seen_edges = set()
        for u in graph.nodes:
            for v, edge in graph.get_neighbors(u):
                edge_key = tuple(sorted([u, v]))
                if edge_key not in seen_edges:
                    total_graph_weight += edge.energy
                    seen_edges.add(edge_key)
        
        self.assertEqual(result['total_cost'], total_graph_weight)

    def test_medium_network(self):
        """Test medium_network.json (Complex connected graph)"""
        graph = self.load_graph("medium_network.json")
        result = calculate_infrastructure_cost(graph)
        
        self.assertTrue(result['success'])
        self.assertTrue(result['is_fully_connected'])

    def test_bottleneck_network(self):
        """Test bottleneck_network.json"""
        graph = self.load_graph("bottleneck_network.json")
        result = calculate_infrastructure_cost(graph)
        
        self.assertTrue(result['success'])
        self.assertTrue(result['is_fully_connected'])


if __name__ == '__main__':
    unittest.main(verbosity=2)