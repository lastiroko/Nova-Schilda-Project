"""
Dijkstra's Algorithm - Single-Source Shortest Path

Finds the minimum-cost path between two nodes in a weighted graph.
Used for calculating energy-efficient flight routes.

Algorithm: Dijkstra's Algorithm
- Uses a priority queue to always process the lowest-cost node next
- Guarantees shortest path for non-negative edge weights

Time Complexity: O((V + E) log V) with priority queue
Space Complexity: O(V)

Used by: F2 (efficient routes), F5 (charging optimization)
"""

import heapq


def dijkstra(graph, start_id, target_id, respect_restrictions=True):
    """
    Find the minimum-energy path from start to target.

    Args:
        graph (Graph): The drone network
        start_id (str): Starting node ID (e.g., hub)
        target_id (str): Target node ID (e.g., delivery point)
        respect_restrictions (bool): If True, skip restricted edges (no-fly zones)

    Returns:
        tuple: (cost, path) where cost is total energy and path is list of node IDs
               Returns (float('inf'), []) if no path exists

    How it works:
        1. Start with cost 0 at start node, infinity for all others
        2. Use priority queue to always pick lowest-cost unvisited node
        3. For each neighbor, check if going through current is cheaper
        4. Stop when we reach target or exhaust all nodes
    """
    # check if nodes exist
    if not graph.has_node(start_id) or not graph.has_node(target_id):
        return float('inf'), []

    # costs[node] = minimum cost to reach this node
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0

    # previous[node] = previous node in optimal path (for path reconstruction)
    previous = {node_id: None for node_id in graph.nodes}

    # visited nodes (once visited, we've found optimal path to that node)
    visited = set()

    # priority queue: (cost, node_id)
    # heapq is a min-heap, so smallest cost comes out first
    priority_queue = [(0, start_id)]

    while priority_queue:
        # get node with smallest cost
        current_cost, current_node = heapq.heappop(priority_queue)

        # skip if already visited (we may have added duplicates)
        if current_node in visited:
            continue

        # mark as visited
        visited.add(current_node)

        # found target - reconstruct and return path
        if current_node == target_id:
            path = reconstruct_path(previous, start_id, target_id)
            return current_cost, path

        # check all neighbors
        for neighbor_id, edge in graph.get_neighbors(current_node):
            # skip restricted edges (no-fly zones)
            if respect_restrictions and edge.restricted:
                continue

            # skip already visited
            if neighbor_id in visited:
                continue

            # calculate new cost through current node
            new_cost = current_cost + edge.energy

            # if this path is better, update
            if new_cost < costs[neighbor_id]:
                costs[neighbor_id] = new_cost
                previous[neighbor_id] = current_node
                heapq.heappush(priority_queue, (new_cost, neighbor_id))

    # target not reachable
    return float('inf'), []


def reconstruct_path(previous, start_id, target_id):
    """
    Reconstruct the path from start to target using the previous pointers.

    Args:
        previous (dict): Maps each node to its predecessor in optimal path
        start_id (str): Starting node
        target_id (str): Target node

    Returns:
        list: Path as list of node IDs from start to target
    """
    path = []
    current = target_id

    # walk backwards from target to start
    while current is not None:
        path.append(current)
        current = previous[current]

    # reverse to get start -> target order
    path.reverse()
    return path
