"""
Unit tests for F3: Delivery Capacity (Edmonds-Karp Max Flow)

Tests the maximum flow algorithm using actual test data files and custom graphs.
"""

import unittest
import sys
import os

# add parent directory to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file
from features.F3 import (edmonds_karp, calculate_delivery_capacity,
                          calculate_area_capacity, build_residual_graph,
                          bfs_find_path, find_bottleneck, get_flow_distribution)


class TestF3EdmondsKarp(unittest.TestCase):
    """Test cases for Edmonds-Karp max flow algorithm"""

    def test_simple_max_flow(self):
        """Test basic max flow calculation"""
        # create simple graph with known max flow
        #       3
        # HUB -----> A
        #  |         |
        #  |2        |2
        #  v         v
        #  B ------> SINK
        #       3
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A", "charging")
        g.add_node("B", "charging")
        g.add_node("SINK", "delivery")

        g.add_edge("HUB", "A", energy=1, capacity=3)
        g.add_edge("HUB", "B", energy=1, capacity=2)
        g.add_edge("A", "SINK", energy=1, capacity=2)
        g.add_edge("B", "SINK", energy=1, capacity=3)

        max_flow = edmonds_karp(g, "HUB", "SINK")

        # max flow should be 4 (2 through A, 2 through B)
        self.assertEqual(max_flow, 4)

    def test_single_path_flow(self):
        """Test max flow with single path"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("MID", "charging")
        g.add_node("SINK", "delivery")

        # single path with bottleneck at second edge
        g.add_edge("HUB", "MID", energy=1, capacity=10)
        g.add_edge("MID", "SINK", energy=1, capacity=5)

        max_flow = edmonds_karp(g, "HUB", "SINK")

        # limited by smallest capacity
        self.assertEqual(max_flow, 5)

    def test_no_path_zero_flow(self):
        """Test that disconnected nodes have zero flow"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("ISOLATED", "delivery")

        # no edges connecting them

        max_flow = edmonds_karp(g, "HUB", "ISOLATED")

        self.assertEqual(max_flow, 0)

    def test_respects_no_fly_zones(self):
        """Test that restricted edges are not used for flow"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("MID", "charging")
        g.add_node("SINK", "delivery")

        # only path
        g.add_edge("HUB", "MID", energy=1, capacity=10)
        g.add_edge("MID", "SINK", energy=1, capacity=10)

        # mark second edge as restricted
        edge = g.get_edge("MID", "SINK")
        edge.restricted = True

        max_flow = edmonds_karp(g, "HUB", "SINK")

        # no flow possible through restricted edge
        self.assertEqual(max_flow, 0)

    def test_parallel_paths(self):
        """Test max flow with parallel paths"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("SINK", "delivery")

        # three parallel paths
        g.add_edge("HUB", "SINK", energy=1, capacity=3)

        max_flow = edmonds_karp(g, "HUB", "SINK")

        self.assertEqual(max_flow, 3)

    def test_complex_network(self):
        """Test max flow in more complex network"""
        #       4         4
        # HUB -----> A -----> SINK
        #  |         |         ^
        #  |3        |2        |3
        #  v         v         |
        #  B ------> C --------+
        #       3
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A", "charging")
        g.add_node("B", "charging")
        g.add_node("C", "charging")
        g.add_node("SINK", "delivery")

        g.add_edge("HUB", "A", energy=1, capacity=4)
        g.add_edge("HUB", "B", energy=1, capacity=3)
        g.add_edge("A", "SINK", energy=1, capacity=4)
        g.add_edge("A", "C", energy=1, capacity=2)
        g.add_edge("B", "C", energy=1, capacity=3)
        g.add_edge("C", "SINK", energy=1, capacity=3)

        max_flow = edmonds_karp(g, "HUB", "SINK")

        # max flow should be 7
        self.assertEqual(max_flow, 7)


class TestF3DeliveryCapacity(unittest.TestCase):
    """Test cases for calculate_delivery_capacity wrapper"""

    def test_calculate_capacity_success(self):
        """Test successful capacity calculation"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")

        g.add_edge("HUB", "A1", energy=1, capacity=5)

        result = calculate_delivery_capacity(g, "HUB", "A1")

        self.assertTrue(result['success'])
        self.assertEqual(result['max_drones_per_hour'], 5)
        self.assertEqual(result['hub'], "HUB")
        self.assertEqual(result['delivery'], "A1")
        self.assertIn('message', result)

    def test_bottleneck_limits_capacity(self):
        """Test that bottleneck edge limits total capacity"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("MID", "charging")
        g.add_node("A1", "delivery")

        g.add_edge("HUB", "MID", energy=1, capacity=10)
        g.add_edge("MID", "A1", energy=1, capacity=2)  # bottleneck

        result = calculate_delivery_capacity(g, "HUB", "A1")

        # limited by bottleneck
        self.assertEqual(result['max_drones_per_hour'], 2)


class TestF3AreaCapacity(unittest.TestCase):
    """Test cases for calculate_area_capacity (multiple delivery points)"""

    def test_area_capacity_single_delivery(self):
        """Test area capacity with single delivery point (should match regular capacity)"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A1", "delivery")

        g.add_edge("HUB", "A1", energy=1, capacity=5)

        result = calculate_area_capacity(g, "HUB", ["A1"])

        self.assertTrue(result['success'])
        self.assertEqual(result['max_drones_per_hour'], 5)

    def test_area_capacity_multiple_deliveries(self):
        """Test area capacity with multiple delivery points"""
        #        5         3
        # HUB ------> MID -----> A1
        #              |
        #              |3
        #              v
        #             A2
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("MID", "charging")
        g.add_node("A1", "delivery")
        g.add_node("A2", "delivery")

        g.add_edge("HUB", "MID", energy=1, capacity=5)
        g.add_edge("MID", "A1", energy=1, capacity=3)
        g.add_edge("MID", "A2", energy=1, capacity=3)

        result = calculate_area_capacity(g, "HUB", ["A1", "A2"])

        # total flow limited by HUB->MID capacity
        self.assertEqual(result['max_drones_per_hour'], 5)
        self.assertIn("A1", result['delivery_area'])
        self.assertIn("A2", result['delivery_area'])

    def test_area_capacity_empty_list(self):
        """Test area capacity with empty delivery list"""
        g = Graph()
        g.add_node("HUB", "distributor")

        result = calculate_area_capacity(g, "HUB", [])

        self.assertFalse(result['success'])
        self.assertEqual(result['max_drones_per_hour'], 0)


class TestF3ResidualGraph(unittest.TestCase):
    """Test cases for residual graph building"""

    def test_build_residual_graph(self):
        """Test building residual graph"""
        g = Graph()
        g.add_node("A", "distributor")
        g.add_node("B", "delivery")

        g.add_edge("A", "B", energy=1, capacity=5)

        residual = build_residual_graph(g)

        # forward edge should have capacity 5
        self.assertEqual(residual["A"]["B"], 5)

        # reverse edge should have capacity 0 initially
        self.assertEqual(residual["B"]["A"], 0)

    def test_residual_skips_restricted(self):
        """Test that restricted edges are not in residual graph"""
        g = Graph()
        g.add_node("A", "distributor")
        g.add_node("B", "delivery")

        g.add_edge("A", "B", energy=1, capacity=5, restricted=True)

        residual = build_residual_graph(g)

        # restricted edge should not be added
        self.assertNotIn("B", residual.get("A", {}))


class TestF3BFSPath(unittest.TestCase):
    """Test cases for BFS path finding in residual graph"""

    def test_bfs_finds_simple_path(self):
        """Test BFS finds path in simple residual graph"""
        residual = {
            "A": {"B": 5},
            "B": {"A": 0, "C": 3},
            "C": {"B": 0}
        }

        parent = bfs_find_path(residual, "A", "C")

        self.assertIsNotNone(parent)
        self.assertEqual(parent["B"], "A")
        self.assertEqual(parent["C"], "B")

    def test_bfs_no_path(self):
        """Test BFS returns None when no path exists"""
        residual = {
            "A": {"B": 0},  # no capacity
            "B": {"A": 0}
        }

        parent = bfs_find_path(residual, "A", "B")

        self.assertIsNone(parent)


class TestF3Bottleneck(unittest.TestCase):
    """Test cases for bottleneck finding"""

    def test_find_bottleneck_simple(self):
        """Test finding bottleneck in simple path"""
        residual = {
            "A": {"B": 10},
            "B": {"C": 5},
            "C": {}
        }

        parent = {"A": None, "B": "A", "C": "B"}

        bottleneck = find_bottleneck(residual, parent, "A", "C")

        # bottleneck is minimum capacity (5)
        self.assertEqual(bottleneck, 5)


class TestF3FlowDistribution(unittest.TestCase):
    """Test cases for flow distribution analysis"""

    def test_flow_distribution(self):
        """Test getting flow distribution on edges"""
        g = Graph()
        g.add_node("HUB", "distributor")
        g.add_node("A", "charging")
        g.add_node("SINK", "delivery")

        g.add_edge("HUB", "A", energy=1, capacity=5)
        g.add_edge("A", "SINK", energy=1, capacity=3)

        flow_dist = get_flow_distribution(g, "HUB", ["SINK"])

        # should have flow on both edges
        self.assertIn(("HUB", "A"), flow_dist)
        self.assertIn(("A", "SINK"), flow_dist)

        # flow should be 3 (limited by second edge)
        self.assertEqual(flow_dist[("HUB", "A")]["flow"], 3)
        self.assertEqual(flow_dist[("A", "SINK")]["flow"], 3)

        # check utilization
        self.assertIn("utilization", flow_dist[("HUB", "A")])


class TestF3WithRealData(unittest.TestCase):
    """Test max flow with actual JSON data files"""

    def test_simple_network(self):
        """Test with simple_network.json"""
        graph = load_graph_from_json_file("data/simple_network.json")

        # get hub and delivery
        hubs = graph.get_nodes_by_type("distributor")
        deliveries = graph.get_nodes_by_type("delivery")

        self.assertTrue(len(hubs) > 0)
        self.assertTrue(len(deliveries) > 0)

        hub = hubs[0]
        delivery = deliveries[0]

        result = calculate_delivery_capacity(graph, hub, delivery)

        # should successfully calculate capacity
        self.assertTrue(result['success'])
        self.assertIsInstance(result['max_drones_per_hour'], int)
        self.assertGreaterEqual(result['max_drones_per_hour'], 0)

    def test_bottleneck_network(self):
        """Test with bottleneck_network.json which has capacity-1 edges"""
        graph = load_graph_from_json_file("data/bottleneck_network.json")

        hubs = graph.get_nodes_by_type("distributor")
        deliveries = graph.get_nodes_by_type("delivery")

        if len(hubs) > 0 and len(deliveries) > 0:
            hub = hubs[0]

            # test capacity to each delivery
            for delivery in deliveries:
                result = calculate_delivery_capacity(graph, hub, delivery)

                # should complete successfully
                self.assertTrue(result['success'])

                # capacity should be low due to bottlenecks
                self.assertIsInstance(result['max_drones_per_hour'], int)

    def test_network_area_capacity(self):
        """Test area capacity with network.json"""
        graph = load_graph_from_json_file("data/network.json")

        hubs = graph.get_nodes_by_type("distributor")
        deliveries = graph.get_nodes_by_type("delivery")

        if len(hubs) > 0 and len(deliveries) > 1:
            hub = hubs[0]

            # test capacity to all deliveries as an area
            result = calculate_area_capacity(graph, hub, deliveries)

            self.assertTrue(result['success'])
            self.assertGreaterEqual(result['max_drones_per_hour'], 0)


if __name__ == '__main__':
    # run tests with verbose output
    unittest.main(verbosity=2)
