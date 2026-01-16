"""
Unit tests for F2: Efficient Flight Routes (Dijkstra's Algorithm)

Tests the shortest path algorithm using actual test data files and custom graphs.
"""

import unittest
import sys
import os

# add parent directory to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file
from features.F2 import find_efficient_route, find_all_routes_from_hub
from src.algorithms.dijkstra import dijkstra, reconstruct_path


class TestF2Dijkstra(unittest.TestCase):
    """Test cases for Dijkstra's algorithm"""

    def test_direct_vs_indirect_path(self):
        """Test that algorithm chooses cheaper indirect path over direct path"""
        # create test graph
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_node("CHARGE", "charging")

        # direct path: HUB->A1 = 10 energy
        g.add_edge("HUB", "A1", energy=10, capacity=3)

        # indirect path: HUB->CHARGE->A1 = 3+4 = 7 energy (cheaper!)
        g.add_edge("HUB", "CHARGE", energy=3, capacity=5)
        g.add_edge("CHARGE", "A1", energy=4, capacity=2)

        cost, path = dijkstra(g, "HUB", "A1")

        # should choose indirect path with lower cost
        self.assertEqual(cost, 7)
        self.assertEqual(path, ["HUB", "CHARGE", "A1"])

    def test_simple_path(self):
        """Test direct path when it's the only option"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")

        g.add_edge("HUB", "A1", energy=15, capacity=3)

        cost, path = dijkstra(g, "HUB", "A1")

        self.assertEqual(cost, 15)
        self.assertEqual(path, ["HUB", "A1"])

    def test_no_path_exists(self):
        """Test behavior when no path exists to target"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_node("ISOLATED", "delivery")

        g.add_edge("HUB", "A1", energy=10, capacity=3)
        # ISOLATED has no edges

        cost, path = dijkstra(g, "HUB", "ISOLATED")

        self.assertEqual(cost, float('inf'))
        self.assertEqual(path, [])

    def test_respects_no_fly_zones(self):
        """Test that algorithm skips restricted edges"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_node("CHARGE", "charging")

        # only path: HUB->CHARGE->A1
        g.add_edge("HUB", "CHARGE", energy=5, capacity=3)
        g.add_edge("CHARGE", "A1", energy=5, capacity=3)

        # mark CHARGE->A1 as restricted (no-fly zone)
        edge = g.get_edge("CHARGE", "A1")
        edge.restricted = True

        cost, path = dijkstra(g, "HUB", "A1")

        # should find no path
        self.assertEqual(cost, float('inf'))
        self.assertEqual(path, [])

    def test_multi_hop_path(self):
        """Test path through multiple intermediate nodes"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("C1", "charging")
        g.add_node("C2", "charging")
        g.add_node("A1", "delivery")

        g.add_edge("HUB", "C1", energy=5, capacity=3)
        g.add_edge("C1", "C2", energy=3, capacity=3)
        g.add_edge("C2", "A1", energy=4, capacity=3)

        cost, path = dijkstra(g, "HUB", "A1")

        self.assertEqual(cost, 12)
        self.assertEqual(path, ["HUB", "C1", "C2", "A1"])

    def test_invalid_start_node(self):
        """Test with non-existent start node"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")

        cost, path = dijkstra(g, "INVALID", "A1")

        self.assertEqual(cost, float('inf'))
        self.assertEqual(path, [])

    def test_invalid_target_node(self):
        """Test with non-existent target node"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")

        cost, path = dijkstra(g, "HUB", "INVALID")

        self.assertEqual(cost, float('inf'))
        self.assertEqual(path, [])


class TestF2EfficientRoute(unittest.TestCase):
    """Test cases for find_efficient_route wrapper function"""

    def test_successful_route(self):
        """Test successful route finding"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_edge("HUB", "A1", energy=10, capacity=3)

        result = find_efficient_route(g, "HUB", "A1")

        self.assertTrue(result['success'])
        self.assertEqual(result['cost'], 10)
        self.assertEqual(result['path'], ["HUB", "A1"])
        self.assertIn('message', result)

    def test_failed_route(self):
        """Test route finding when no path exists"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("ISOLATED", "delivery")

        result = find_efficient_route(g, "HUB", "ISOLATED")

        self.assertFalse(result['success'])
        self.assertIsNone(result['cost'])
        self.assertEqual(result['path'], [])
        self.assertIn('No path found', result['message'])


class TestF2AllRoutes(unittest.TestCase):
    """Test cases for find_all_routes_from_hub function"""

    def test_all_routes_from_hub(self):
        """Test finding routes to all delivery points"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_node("A2", "delivery")
        g.add_node("CHARGE", "charging")

        g.add_edge("HUB", "A1", energy=10, capacity=3)
        g.add_edge("HUB", "CHARGE", energy=5, capacity=3)
        g.add_edge("CHARGE", "A2", energy=8, capacity=3)

        routes = find_all_routes_from_hub(g, "HUB")

        # should have routes to both delivery points
        self.assertIn("A1", routes)
        self.assertIn("A2", routes)

        # verify A1 route
        self.assertEqual(routes["A1"]["cost"], 10)
        self.assertTrue(routes["A1"]["reachable"])

        # verify A2 route
        self.assertEqual(routes["A2"]["cost"], 13)
        self.assertTrue(routes["A2"]["reachable"])

    def test_some_unreachable_deliveries(self):
        """Test when some delivery points are unreachable"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")
        g.add_node("ISOLATED", "delivery")

        g.add_edge("HUB", "A1", energy=10, capacity=3)
        # ISOLATED has no path

        routes = find_all_routes_from_hub(g, "HUB")

        # A1 should be reachable
        self.assertTrue(routes["A1"]["reachable"])
        self.assertIsNotNone(routes["A1"]["cost"])

        # ISOLATED should not be reachable
        self.assertFalse(routes["ISOLATED"]["reachable"])
        self.assertIsNone(routes["ISOLATED"]["cost"])


class TestF2WithRealData(unittest.TestCase):
    """Test Dijkstra with actual JSON data files"""

    def test_simple_network(self):
        """Test with simple_network.json"""
        graph = load_graph_from_json_file("data/simple_network.json")

        # get first hub
        hubs = graph.get_nodes_by_type("distributor")
        self.assertTrue(len(hubs) > 0)
        hub = hubs[0]

        # get delivery points
        deliveries = graph.get_nodes_by_type("delivery")
        self.assertTrue(len(deliveries) > 0)

        # find route to first delivery point
        delivery = deliveries[0]
        result = find_efficient_route(graph, hub, delivery)

        # should find a path
        self.assertTrue(result['success'])
        self.assertIsNotNone(result['cost'])
        self.assertTrue(len(result['path']) > 0)
        self.assertEqual(result['path'][0], hub)
        self.assertEqual(result['path'][-1], delivery)

    def test_network_with_multiple_hubs(self):
        """Test with network.json which has multiple hubs"""
        graph = load_graph_from_json_file("data/network.json")

        hubs = graph.get_nodes_by_type("distributor")
        deliveries = graph.get_nodes_by_type("delivery")

        # test from each hub
        for hub in hubs:
            routes = find_all_routes_from_hub(graph, hub)

            # should have route info for all deliveries
            self.assertEqual(len(routes), len(deliveries))

            # each route should have required fields
            for delivery_id, route_info in routes.items():
                self.assertIn('cost', route_info)
                self.assertIn('path', route_info)
                self.assertIn('reachable', route_info)

    def test_disconnected_network(self):
        """Test with disconnected_network.json"""
        graph = load_graph_from_json_file("data/disconnected_network.json")

        # get first hub
        hubs = graph.get_nodes_by_type("distributor")
        self.assertTrue(len(hubs) > 0)
        hub = hubs[0]

        # find all routes
        routes = find_all_routes_from_hub(graph, hub)

        # some should be reachable, some not
        reachable_count = sum(1 for r in routes.values() if r['reachable'])
        unreachable_count = sum(1 for r in routes.values() if not r['reachable'])

        # in a disconnected network, should have both
        self.assertTrue(unreachable_count > 0, "Disconnected network should have unreachable nodes")


class TestF2PathReconstruction(unittest.TestCase):
    """Test path reconstruction helper function"""

    def test_reconstruct_simple_path(self):
        """Test reconstructing a simple path"""
        previous = {
            "A": None,
            "B": "A",
            "C": "B"
        }

        path = reconstruct_path(previous, "A", "C")
        self.assertEqual(path, ["A", "B", "C"])

    def test_reconstruct_single_node(self):
        """Test reconstructing path with single node"""
        previous = {
            "A": None
        }

        path = reconstruct_path(previous, "A", "A")
        self.assertEqual(path, ["A"])


if __name__ == '__main__':
    # run tests with verbose output
    unittest.main(verbosity=2)
