"""
F2: Efficient Flight Routes - Dijkstra's Algorithm

Finds the minimum-energy path from a distribution hub to a delivery location.

Algorithm: Dijkstra's Algorithm
- Uses a priority queue to always process the lowest-cost node next
- Guarantees shortest path for non-negative edge weights

Time Complexity: O((V + E) log V) with priority queue
Space Complexity: O(V)
"""

import sys
sys.path.append('..')

from src.Graph.graph import Graph
from src.algorithms.dijkstra import dijkstra


def find_efficient_route(graph: Graph, hub_id, delivery_id):
    """
    F2 Main Function: Find the most energy-efficient route.

    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID
        delivery_id (str): Delivery point ID

    Returns:
        dict: Result containing cost, path, and success status
    """
    cost, path = dijkstra(graph, hub_id, delivery_id)

    if cost == float('inf'):
        return {
            'success': False,
            'message': f'No path found from {hub_id} to {delivery_id}',
            'cost': None,
            'path': []
        }

    return {
        'success': True,
        'message': f'Found optimal route with {cost} energy',
        'cost': cost,
        'path': path
    }


def find_all_routes_from_hub(graph: Graph, hub_id):
    """
    Find optimal routes from hub to all delivery points.

    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID

    Returns:
        dict: Maps delivery_id -> {cost, path}
    """
    delivery_points = graph.get_nodes_by_type('delivery')
    routes = {}

    for delivery_id in delivery_points:
        cost, path = dijkstra(graph, hub_id, delivery_id)
        routes[delivery_id] = {
            'cost': cost if cost != float('inf') else None,
            'path': path,
            'reachable': cost != float('inf')
        }

    return routes
