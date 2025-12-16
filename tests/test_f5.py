"""
Unit tests for F5: Optimize Charging Placement

Tests the greedy optimization algorithm across ALL available datasets.
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file
from features.F5 import optimize_charging_placement

class TestF5Optimization(unittest.TestCase):
    
    def setUp(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')

    def load_graph(self, filename):
        path = os.path.join(self.data_dir, filename)
        if not os.path.exists(path):
            self.skipTest(f"{filename} not found")
        return load_graph_from_json_file(path)

    def test_simple_line_logic(self):
        """
        Test manual graph: HUB -- A -- B.
        Existing Charger: HUB.
        Cost: HUB->A=10, A->B=10.
        Current Avg Dist: (10 + 20) / 2 = 15.
        
        Placing charger at A:
        A->A=0, A->B=10.
        Avg Dist: (0 + 10) / 2 = 5.
        
        Placing charger at B:
        B->A=10 (via A), B->B=0.
        Avg Dist: (10 + 0) / 2 = 5.
        """
        g = Graph()
        g.add_node("HUB", "charging")
        g.add_node("A", "delivery")
        g.add_node("B", "delivery")
        g.add_edge("HUB", "A", energy=10, bidirectional=True)
        g.add_edge("A", "B", energy=10, bidirectional=True)
        
        result = optimize_charging_placement(g, k_stations=1)
        
        self.assertTrue(result['success'])
        # It should pick A or B
        self.assertIn(result['new_placements'][0], ["A", "B"])
        self.assertLess(result['final_avg_dist'], result['initial_avg_dist'])

    def test_network_json(self):
        """Test F5 on the main project network."""
        graph = self.load_graph("network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])
        self.assertEqual(len(result['new_placements']), 1)
        # Improvement should be non-negative
        self.assertGreaterEqual(result['improvement'], 0)

    def test_simple_network(self):
        """Test F5 on simple_network.json"""
        graph = self.load_graph("simple_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])

    def test_medium_network(self):
        """Test F5 on medium_network.json"""
        graph = self.load_graph("medium_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])

    def test_disconnected_network(self):
        """
        Test F5 on disconnected_network.json.
        Even if the graph is split, the algorithm should pick a node
        that minimizes distance within the accessible component(s).
        It should NOT crash.
        """
        graph = self.load_graph("disconnected_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        
        self.assertTrue(result['success'])
        self.assertEqual(len(result['new_placements']), 1)
        # Even if score remains "Inf" (due to unreachability), 
        # it should return a recommendation.

    def test_bottleneck_network(self):
        """Test F5 on bottleneck_network.json"""
        graph = self.load_graph("bottleneck_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])

    def test_resilience_network(self):
        """
        Test F5 on resilience_network.json (Linear Chain).
        Adding a charger in the middle of a long chain is a classic
        optimization scenario.
        """
        graph = self.load_graph("resilience_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])

    def test_modified_network(self):
        """Test F5 on modified_network.json"""
        graph = self.load_graph("modified_network.json")
        result = optimize_charging_placement(graph, k_stations=1)
        self.assertTrue(result['success'])


if __name__ == '__main__':
    unittest.main(verbosity=2)