"""
F1: Check Reachability - Breadth-First Search (BFS)

Verifies whether all delivery points in a drone network are reachable
from a distribution hub.

Algorithm: Breadth-First Search (BFS)
Time Complexity: O(V + E)
Space Complexity: O(V)

Problem Type: Graph Traversal / Connectivity Check
"""

from collections import deque
import sys
sys.path.append('..')

from src.Graph.graph import Graph


def bfs(graph, start_id):
    """
    Perform breadth-first search to find all nodes reachable from start.

    Args:
        graph (Graph): The drone network
        start_id (str): Starting node ID (typically a distribution hub)

    Returns:
        set: Set of all node IDs reachable from start

    How it works:
        1. Initialize queue with start node
        2. Mark start as visited
        3. Process each node: explore all unvisited neighbors
        4. Continue until queue is empty
    """
    # check if start node exists
    if not graph.has_node(start_id):
        return set()

    # track visited nodes
    # initialize a set with the start node and a queue containing only start
    visited = {start_id}

    # queue for BFS (FIFO: first in, first out)
    queue = deque([start_id])

    # process nodes level by level
    while queue:
        # get next node to process
        current = queue.popleft()

        # explore all neighbors
        for neighbor_id, edge in graph.get_neighbors(current):
            # skip restricted edges (no-fly zones)
            if edge.restricted:
                continue

            # skip already visited nodes
            if neighbor_id in visited:
                continue

            # mark as visited and add to queue
            visited.add(neighbor_id)
            queue.append(neighbor_id)

    return visited


def check_reachability(graph, hub_id):
    """
    Main Function: Check if all delivery points are reachable from hub.

    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID

    Returns:
        dict: Result containing:
            - success (bool): Whether operation completed
            - hub (str): Hub that was checked
            - reachable (list): List of reachable delivery point IDs
            - unreachable (list): List of unreachable delivery point IDs
            - message (str): Human-readable summary
    """
    # validate hub exists
    if not graph.has_node(hub_id):
        return {
            'success': False,
            'message': f'Hub {hub_id} does not exist',
            'hub': hub_id,
            'reachable': [],
            'unreachable': []
        }

    # find all reachable nodes using BFS
    visited = bfs(graph, hub_id)

    # get all delivery points in the network
    all_deliveries = graph.get_nodes_by_type('delivery')

    # separate into reachable and unreachable
    reachable = [d for d in all_deliveries if d in visited]
    unreachable = [d for d in all_deliveries if d not in visited]

    # create result
    total = len(all_deliveries)
    reachable_count = len(reachable)

    return {
        'success': True,
        'hub': hub_id,
        'reachable': reachable,
        'unreachable': unreachable,
        'total_deliveries': total,
        'reachable_count': reachable_count,
        'unreachable_count': len(unreachable),
        'all_reachable': len(unreachable) == 0,
        'message': f'{reachable_count}/{total} delivery points reachable from {hub_id}'
    }


def check_all_hubs(graph):
    """
    Check reachability from all distribution hubs in the network.

    Args:
        graph (Graph): The drone network

    Returns:
        dict: Maps hub_id -> reachability result
    """
    hubs = graph.get_nodes_by_type('distributor')
    results = {}

    for hub_id in hubs:
        results[hub_id] = check_reachability(graph, hub_id)

    return results
