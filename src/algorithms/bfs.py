"""
BFS (Breadth-First Search) Implementations

Common graph traversal algorithm used across multiple features:
- F1: Reachability checking
- F3: Finding augmenting paths in max flow
- F4: Counting connected components

Time Complexity: O(V + E)
Space Complexity: O(V)
"""

from collections import deque


def bfs_reachable(graph, start_id, respect_restrictions=True):
    """
    Find all nodes reachable from start using BFS.

    Args:
        graph (Graph): The drone network
        start_id (str): Starting node ID
        respect_restrictions (bool): If True, skip restricted edges (no-fly zones)

    Returns:
        set: All reachable node IDs from start

    How it works:
        1. Initialize queue with start node
        2. Mark start as visited
        3. Process each node: explore all unvisited neighbors
        4. Continue until queue is empty

    Used by: F1 (reachability), F4 (connected components)
    """
    # check if start node exists
    if not graph.has_node(start_id):
        return set()

    # track visited nodes
    visited = {start_id}

    # queue for BFS (FIFO: first in, first out)
    queue = deque([start_id])

    # process nodes level by level
    while queue:
        current = queue.popleft()

        # explore all neighbors
        for neighbor_id, edge in graph.get_neighbors(current):
            # skip restricted edges if requested
            if respect_restrictions and edge.restricted:
                continue

            # skip already visited nodes
            if neighbor_id in visited:
                continue

            # mark as visited and add to queue
            visited.add(neighbor_id)
            queue.append(neighbor_id)

    return visited


def bfs_find_path(adjacency, start_id, end_id):
    """
    Find a path from start to end using BFS on a dict-based adjacency structure.
    Returns parent pointers for path reconstruction.

    This variant works with residual graphs (dict of dicts) rather than Graph objects.

    Args:
        adjacency (dict): Dict-based adjacency where adjacency[u][v] = capacity
        start_id (str): Source node
        end_id (str): Target node

    Returns:
        dict or None: Parent pointers if path exists, None otherwise
                     parent[node] = previous node in path

    How it works:
        1. Start BFS from source
        2. Only traverse edges with capacity > 0
        3. Stop when we reach the sink
        4. Return parent pointers for path reconstruction

    Used by: F3 (max flow augmenting paths)
    """
    parent = {start_id: None}
    visited = {start_id}
    queue = deque([start_id])

    while queue:
        current = queue.popleft()

        # check all neighbors in adjacency structure
        if current not in adjacency:
            continue

        for neighbor, capacity in adjacency[current].items():
            # only consider edges with available capacity
            if neighbor not in visited and capacity > 0:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

                # found target - return path
                if neighbor == end_id:
                    return parent

    # no path to target
    return None
