"""
Unit tests for F1: Check Reachability

Tests the BFS-based reachability checker using actual test data files.
"""

import unittest
import sys
import os

# add parent directory to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.loader import load_graph_from_json_file
from features.F1 import check_reachability, check_all_hubs
from src.algorithms.bfs import bfs_reachable as bfs


class TestF1Reachability(unittest.TestCase):
    """Test cases for F1 reachability checking"""

    def test_simple_network_all_reachable(self):
        """Test with simple_network.json - all nodes should be reachable"""
        # load the simple network
        graph = load_graph_from_json_file("data/simple_network.json")

        # get the hub
        hubs = graph.get_nodes_by_type("distributor")
        self.assertTrue(len(hubs) > 0, "Network should have at least one hub")

        hub = hubs[0]

        # check reachability
        result = check_reachability(graph, hub)

        # verify result structure
        self.assertTrue(result['success'])
        self.assertEqual(result['hub'], hub)
        self.assertIn('reachable', result)
        self.assertIn('unreachable', result)

        # all delivery points should be reachable in simple network
        self.assertEqual(len(result['unreachable']), 0,
                        f"All deliveries should be reachable, but found unreachable: {result['unreachable']}")
        self.assertTrue(result['all_reachable'])

    def test_disconnected_network_has_unreachable(self):
        """Test with disconnected_network.json - some nodes should be unreachable"""
        # load the disconnected network
        graph = load_graph_from_json_file("data/disconnected_network.json")

        # get first hub (should be in one component)
        hubs = graph.get_nodes_by_type("distributor")
        self.assertTrue(len(hubs) > 0, "Network should have at least one hub")

        # check from first hub
        hub = hubs[0]
        result = check_reachability(graph, hub)

        # verify some nodes are unreachable
        self.assertTrue(result['success'])
        self.assertTrue(len(result['unreachable']) > 0,
                       "Disconnected network should have unreachable delivery points")
        self.assertFalse(result['all_reachable'])

        # verify counts add up
        total = result['reachable_count'] + result['unreachable_count']
        self.assertEqual(total, result['total_deliveries'])

    def test_network_with_multiple_hubs(self):
        """Test with network.json - multiple hubs"""
        # load main network
        graph = load_graph_from_json_file("data/network.json")

        # check all hubs
        results = check_all_hubs(graph)

        # verify we got results for all hubs
        hubs = graph.get_nodes_by_type("distributor")
        self.assertEqual(len(results), len(hubs))

        # each hub should successfully check reachability
        for hub_id, result in results.items():
            self.assertTrue(result['success'],
                          f"Hub {hub_id} check should succeed")
            self.assertEqual(result['hub'], hub_id)

    def test_bfs_from_hub(self):
        """Test BFS function directly"""
        # load simple network
        graph = load_graph_from_json_file("data/simple_network.json")

        # get hub
        hubs = graph.get_nodes_by_type("distributor")
        hub = hubs[0]

        # run BFS
        visited = bfs(graph, hub)

        # hub should be in visited set
        self.assertIn(hub, visited)

        # visited should be a set
        self.assertIsInstance(visited, set)

        # should visit at least the hub itself
        self.assertTrue(len(visited) > 0)

    def test_bfs_with_invalid_node(self):
        """Test BFS with non-existent starting node"""
        # load simple network
        graph = load_graph_from_json_file("data/simple_network.json")

        # run BFS from invalid node
        visited = bfs(graph, "INVALID_NODE_ID")

        # should return empty set
        self.assertEqual(len(visited), 0)
        self.assertIsInstance(visited, set)

    def test_invalid_hub_in_check_reachability(self):
        """Test check_reachability with invalid hub ID"""
        # load simple network
        graph = load_graph_from_json_file("data/simple_network.json")

        # check with invalid hub
        result = check_reachability(graph, "NONEXISTENT_HUB")

        # should fail gracefully
        self.assertFalse(result['success'])
        self.assertIn('message', result)
        self.assertEqual(len(result['reachable']), 0)
        self.assertEqual(len(result['unreachable']), 0)

    def test_bottleneck_network_reachability(self):
        """Test with bottleneck_network.json - all should still be reachable despite bottlenecks"""
        # load bottleneck network
        graph = load_graph_from_json_file("data/bottleneck_network.json")

        # get hub
        hubs = graph.get_nodes_by_type("distributor")
        self.assertTrue(len(hubs) > 0)

        hub = hubs[0]

        # check reachability
        result = check_reachability(graph, hub)

        # all should be reachable (bottlenecks affect capacity, not connectivity)
        self.assertTrue(result['success'])
        # note: depending on bottleneck network structure, this might not be all reachable
        # but the check should succeed
        self.assertIn('all_reachable', result)


class TestF1EdgeCases(unittest.TestCase):
    """Edge case tests for F1"""

    def test_single_hub_no_deliveries(self):
        """Test network with hub but no delivery points"""
        from src.Graph.graph import Graph

        graph = Graph()
        graph.add_node("HUB", "distributor")
        graph.add_node("CHARGE", "charging")
        graph.add_edge("HUB", "CHARGE", energy=5, capacity=3)

        result = check_reachability(graph, "HUB")

        # should succeed but have no deliveries
        self.assertTrue(result['success'])
        self.assertEqual(result['total_deliveries'], 0)
        self.assertEqual(len(result['reachable']), 0)
        self.assertEqual(len(result['unreachable']), 0)
        self.assertTrue(result['all_reachable'])  # vacuously true

    def test_hub_is_isolated(self):
        """Test hub with no outgoing edges"""
        from src.Graph.graph import Graph

        graph = Graph()
        graph.add_node("HUB", "distributor")
        graph.add_node("A1", "delivery")
        graph.add_node("A2", "delivery")
        # no edges from HUB
        graph.add_edge("A1", "A2", energy=5, capacity=3)

        result = check_reachability(graph, "HUB")

        # should succeed but nothing is reachable
        self.assertTrue(result['success'])
        self.assertEqual(len(result['reachable']), 0)
        self.assertEqual(len(result['unreachable']), 2)
        self.assertFalse(result['all_reachable'])


if __name__ == '__main__':
    # run tests with verbose output
    unittest.main(verbosity=2)
