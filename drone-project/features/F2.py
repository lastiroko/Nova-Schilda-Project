"""
F2: Efficient Flight Routes - Dijkstra's Algorithm

Finds the minimum-energy path from a distribution hub to a delivery location.

Algorithm: Dijkstra's Algorithm
- Uses a priority queue to always process the lowest-cost node next
- Guarantees shortest path for non-negative edge weights

Time Complexity: O((V + E) log V) with priority queue
Space Complexity: O(V)
"""

import heapq
import sys
sys.path.append('..')

from src.Graph.graph import Graph


def dijkstra(graph, start_id, target_id):
    """
    Find the minimum-energy path from start to target.
    
    Args:
        graph (Graph): The drone network
        start_id (str): Starting node ID (e.g., hub)
        target_id (str): Target node ID (e.g., delivery point)
    
    Returns:
        tuple: (cost, path) where cost is total energy and path is list of node IDs
               Returns (float('inf'), []) if no path exists
    
    How it works:
        1. Start with cost 0 at start node, infinity for all others
        2. Use priority queue to always pick lowest-cost unvisited node
        3. For each neighbor, check if going through current is cheaper
        4. Stop when we reach target or exhaust all nodes
    """
    # Check if nodes exist
    if not graph.has_node(start_id) or not graph.has_node(target_id):
        return float('inf'), []
    
    # costs[node] = minimum cost to reach this node
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0
    
    # previous[node] = previous node in optimal path (for path reconstruction)
    previous = {node_id: None for node_id in graph.nodes}
    
    # visited nodes (once visited, we've found optimal path to that node)
    visited = set()
    
    # Priority queue: (cost, node_id)
    # heapq is a min-heap, so smallest cost comes out first
    priority_queue = [(0, start_id)]
    
    while priority_queue:
        # Get node with smallest cost
        current_cost, current_node = heapq.heappop(priority_queue)
        
        # Skip if already visited (we may have added duplicates)
        if current_node in visited:
            continue
        
        # Mark as visited
        visited.add(current_node)
        
        # Found target - reconstruct and return path
        if current_node == target_id:
            path = reconstruct_path(previous, start_id, target_id)
            return current_cost, path
        
        # Check all neighbors
        for neighbor_id, edge in graph.get_neighbors(current_node):
            # Skip restricted edges (no-fly zones)
            if edge.restricted:
                continue
            
            # Skip already visited
            if neighbor_id in visited:
                continue
            
            # Calculate new cost through current node
            new_cost = current_cost + edge.energy
            
            # If this path is better, update
            if new_cost < costs[neighbor_id]:
                costs[neighbor_id] = new_cost
                previous[neighbor_id] = current_node
                heapq.heappush(priority_queue, (new_cost, neighbor_id))
    
    # Target not reachable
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
    
    # Walk backwards from target to start
    while current is not None:
        path.append(current)
        current = previous[current]
    
    # Reverse to get start -> target order
    path.reverse()
    return path


def find_efficient_route(graph, hub_id, delivery_id):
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


def find_all_routes_from_hub(graph, hub_id):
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


# Testing
if __name__ == "__main__":
    print("=== F2: Testing Dijkstra's Algorithm ===\n")
    
    # Create test graph
    g = Graph()
    
    # Add nodes
    g.add_node("HUB", "distributor")
    g.add_node("A1", "delivery")
    g.add_node("A2", "delivery")
    g.add_node("A3", "delivery")
    g.add_node("CHARGE", "charging")
    
    # Add edges with different energy costs
    g.add_edge("HUB", "A1", energy=10, capacity=3)
    g.add_edge("HUB", "CHARGE", energy=3, capacity=5)
    g.add_edge("CHARGE", "A1", energy=4, capacity=2)  # HUB->CHARGE->A1 = 7 (cheaper!)
    g.add_edge("A1", "A2", energy=5, capacity=2)
    g.add_edge("CHARGE", "A3", energy=8, capacity=2)
    
    print("Graph created:")
    print(f"  Nodes: {list(g.nodes.keys())}")
    print()
    
    # Test 1: Direct vs indirect path
    print("Test 1: HUB to A1")
    print("  Direct: HUB->A1 = 10 energy")
    print("  Indirect: HUB->CHARGE->A1 = 3+4 = 7 energy")
    result = find_efficient_route(g, "HUB", "A1")
    print(f"  Result: {result}")
    print()
    
    # Test 2: Longer path
    print("Test 2: HUB to A2")
    result = find_efficient_route(g, "HUB", "A2")
    print(f"  Result: {result}")
    print()
    
    # Test 3: All routes from hub
    print("Test 3: All routes from HUB")
    all_routes = find_all_routes_from_hub(g, "HUB")
    for delivery_id, route_info in all_routes.items():
        print(f"  {delivery_id}: cost={route_info['cost']}, path={route_info['path']}")
    
    print("\n=== Tests Complete ===")