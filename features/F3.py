"""
F3: Delivery Capacity - Edmonds-Karp Algorithm (Max Flow)

Calculates how many drones can simultaneously deliver from a distribution hub
to a delivery area without exceeding corridor capacity.

Algorithm: Edmonds-Karp (Ford-Fulkerson with BFS)
- Finds augmenting paths using BFS (guarantees polynomial time)
- Pushes flow through paths until no more paths exist

Time Complexity: O(V * E^2)
Space Complexity: O(V + E) for residual graph
"""

from collections import deque
import sys
sys.path.append('..')

from src.Graph.graph import Graph


def edmonds_karp(graph, source_id, sink_id):
    """
    Find maximum flow from source to sink using Edmonds-Karp algorithm.
    
    Args:
        graph (Graph): The drone network
        source_id (str): Source node ID (e.g., hub)
        sink_id (str): Sink node ID (e.g., delivery point)
    
    Returns:
        int: Maximum flow value (max drones per time unit)
    
    How it works:
        1. Build residual graph (tracks remaining capacity)
        2. Use BFS to find path from source to sink with available capacity
        3. Find bottleneck (minimum capacity) along path
        4. Push flow, update residual capacities
        5. Repeat until no path exists
    
    Why reverse edges?
        Reverse edges let us "undo" flow decisions. This is crucial because
        our first path choice might not be optimal.
    """
    # Check if nodes exist
    if not graph.has_node(source_id) or not graph.has_node(sink_id):
        return 0
    
    # Build residual graph
    # residual[from][to] = remaining capacity
    residual = build_residual_graph(graph)
    
    max_flow = 0
    
    # Keep finding augmenting paths until none exist
    while True:
        # BFS to find path with available capacity
        parent = bfs_find_path(residual, source_id, sink_id)
        
        # No path found - we're done
        if parent is None:
            break
        
        # Find bottleneck (minimum capacity along path)
        bottleneck = find_bottleneck(residual, parent, source_id, sink_id)
        
        # Update residual capacities
        update_residual(residual, parent, source_id, sink_id, bottleneck)
        
        # Add to total flow
        max_flow += bottleneck
    
    return max_flow


def build_residual_graph(graph):
    """
    Build initial residual graph from the original graph.
    
    Args:
        graph (Graph): Original network
    
    Returns:
        dict: residual[from][to] = remaining capacity
    """
    residual = {}
    
    # Initialize empty dicts for all nodes
    for node_id in graph.nodes:
        residual[node_id] = {}
    
    # Add capacities from edges
    for node_id in graph.nodes:
        for neighbor_id, edge in graph.get_neighbors(node_id):
            # Skip restricted edges
            if edge.restricted:
                continue
            
            # Set forward capacity
            residual[node_id][neighbor_id] = edge.capacity
            
            # Initialize reverse capacity to 0 (if not already set)
            if neighbor_id not in residual:
                residual[neighbor_id] = {}
            if node_id not in residual[neighbor_id]:
                residual[neighbor_id][node_id] = 0
    
    return residual


def bfs_find_path(residual, source_id, sink_id):
    """
    Use BFS to find a path from source to sink with available capacity.
    
    Args:
        residual (dict): Residual graph
        source_id (str): Source node
        sink_id (str): Sink node
    
    Returns:
        dict: parent pointers if path found, None otherwise
    """
    parent = {source_id: None}
    visited = {source_id}
    queue = deque([source_id])
    
    while queue:
        current = queue.popleft()
        
        # Check all neighbors in residual graph
        if current not in residual:
            continue
            
        for neighbor, capacity in residual[current].items():
            # Only consider edges with available capacity
            if neighbor not in visited and capacity > 0:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)
                
                # Found sink - return path
                if neighbor == sink_id:
                    return parent
    
    # No path to sink
    return None


def find_bottleneck(residual, parent, source_id, sink_id):
    """
    Find the minimum capacity along the path (bottleneck).
    
    Args:
        residual (dict): Residual graph
        parent (dict): Parent pointers from BFS
        source_id (str): Source node
        sink_id (str): Sink node
    
    Returns:
        int: Bottleneck capacity
    """
    bottleneck = float('inf')
    current = sink_id
    
    # Walk backwards from sink to source
    while current != source_id:
        prev = parent[current]
        capacity = residual[prev][current]
        bottleneck = min(bottleneck, capacity)
        current = prev
    
    return bottleneck


def update_residual(residual, parent, source_id, sink_id, flow):
    """
    Update residual capacities after pushing flow through path.
    
    Args:
        residual (dict): Residual graph (modified in place)
        parent (dict): Parent pointers from BFS
        source_id (str): Source node
        sink_id (str): Sink node
        flow (int): Amount of flow to push
    """
    current = sink_id
    
    # Walk backwards from sink to source
    while current != source_id:
        prev = parent[current]
        
        # Decrease forward capacity
        residual[prev][current] -= flow
        
        # Increase reverse capacity
        if current not in residual:
            residual[current] = {}
        if prev not in residual[current]:
            residual[current][prev] = 0
        residual[current][prev] += flow
        
        current = prev


def calculate_delivery_capacity(graph, hub_id, delivery_id):
    """
    F3 Main Function: Calculate delivery capacity to a single point.
    
    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID
        delivery_id (str): Delivery point ID
    
    Returns:
        dict: Result containing max flow and status
    """
    max_flow = edmonds_karp(graph, hub_id, delivery_id)
    
    return {
        'success': True,
        'hub': hub_id,
        'delivery': delivery_id,
        'max_drones_per_hour': max_flow,
        'message': f'Maximum {max_flow} drones can deliver simultaneously from {hub_id} to {delivery_id}'
    }


def calculate_area_capacity(graph, hub_id, delivery_ids):
    """
    Calculate delivery capacity to an urban area (multiple delivery points).
    
    Creates a "super sink" connected to all delivery points.
    
    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID
        delivery_ids (list): List of delivery point IDs in the area
    
    Returns:
        dict: Result containing max flow to the entire area
    """
    if len(delivery_ids) == 0:
        return {
            'success': False,
            'message': 'No delivery points specified',
            'max_drones_per_hour': 0
        }
    
    # For single delivery point, use regular max flow
    if len(delivery_ids) == 1:
        return calculate_delivery_capacity(graph, hub_id, delivery_ids[0])
    
    # Build residual graph with super sink
    residual = build_residual_graph(graph)
    
    # Add super sink connected to all delivery points with infinite capacity
    super_sink = "__SUPER_SINK__"
    residual[super_sink] = {}
    
    for delivery_id in delivery_ids:
        if delivery_id in residual:
            # Connect delivery to super sink with "infinite" capacity
            residual[delivery_id][super_sink] = float('inf')
    
    # Run max flow to super sink
    max_flow = 0
    
    while True:
        parent = bfs_find_path(residual, hub_id, super_sink)
        
        if parent is None:
            break
        
        bottleneck = find_bottleneck(residual, parent, hub_id, super_sink)
        
        # Handle infinite capacity edge to super sink
        if bottleneck == float('inf'):
            bottleneck = 1000000  # Large but finite number
        
        update_residual(residual, parent, hub_id, super_sink, bottleneck)
        max_flow += bottleneck
    
    return {
        'success': True,
        'hub': hub_id,
        'delivery_area': delivery_ids,
        'max_drones_per_hour': max_flow,
        'message': f'Maximum {max_flow} drones can deliver to area {delivery_ids}'
    }


def get_flow_distribution(graph, hub_id, delivery_ids):
    """
    Get the flow distribution showing how capacity is used across edges.
    
    Args:
        graph (Graph): The drone network
        hub_id (str): Distribution hub ID
        delivery_ids (list): Delivery points
    
    Returns:
        dict: Flow information for each edge
    """
    # Build residual graph
    residual = build_residual_graph(graph)
    original_capacities = {}
    
    # Store original capacities
    for from_node in residual:
        for to_node, cap in residual[from_node].items():
            if cap > 0:
                original_capacities[(from_node, to_node)] = cap
    
    # Add super sink if multiple delivery points
    if len(delivery_ids) > 1:
        super_sink = "__SUPER_SINK__"
        residual[super_sink] = {}
        for delivery_id in delivery_ids:
            if delivery_id in residual:
                residual[delivery_id][super_sink] = float('inf')
        sink = super_sink
    else:
        sink = delivery_ids[0]
    
    # Run max flow
    while True:
        parent = bfs_find_path(residual, hub_id, sink)
        if parent is None:
            break
        bottleneck = find_bottleneck(residual, parent, hub_id, sink)
        if bottleneck == float('inf'):
            bottleneck = 1000000
        update_residual(residual, parent, hub_id, sink, bottleneck)
    
    # Calculate flow on each edge
    flow_distribution = {}
    for (from_node, to_node), original_cap in original_capacities.items():
        remaining_cap = residual.get(from_node, {}).get(to_node, 0)
        flow = original_cap - remaining_cap
        if flow > 0:
            flow_distribution[(from_node, to_node)] = {
                'flow': flow,
                'capacity': original_cap,
                'utilization': f'{(flow/original_cap)*100:.1f}%'
            }
    
    return flow_distribution


# Testing
if __name__ == "__main__":
    print("=== F3: Testing Edmonds-Karp (Max Flow) ===\n")
    
    # Create test graph
    g = Graph()
    
    # Add nodes
    g.add_node("HUB", "distributor")
    g.add_node("A", "delivery")
    g.add_node("B", "charging")
    g.add_node("C", "delivery")
    g.add_node("SINK", "delivery")
    
    # Add edges with capacities
    #       3
    # HUB -----> A
    #  |         |
    #  |2        |2
    #  v         v
    #  B ------> SINK
    #       3
    g.add_edge("HUB", "A", energy=1, capacity=3)
    g.add_edge("HUB", "B", energy=1, capacity=2)
    g.add_edge("A", "SINK", energy=1, capacity=2)
    g.add_edge("B", "SINK", energy=1, capacity=3)
    
    print("Graph created:")
    print("  HUB --(cap 3)--> A --(cap 2)--> SINK")
    print("  HUB --(cap 2)--> B --(cap 3)--> SINK")
    print()
    
    # Test 1: Max flow to single sink
    print("Test 1: Max flow from HUB to SINK")
    result = calculate_delivery_capacity(g, "HUB", "SINK")
    print(f"  {result}")
    print("  Expected: 4 (2 through A, 2 through B)")
    print()
    
    # Test 2: Create graph for area capacity
    g2 = Graph()
    g2.add_node("HUB", "distributor")
    g2.add_node("A1", "delivery")
    g2.add_node("A2", "delivery")
    g2.add_node("MID", "charging")
    
    g2.add_edge("HUB", "MID", energy=1, capacity=5)
    g2.add_edge("MID", "A1", energy=1, capacity=3)
    g2.add_edge("MID", "A2", energy=1, capacity=3)
    
    print("Test 2: Max flow to area [A1, A2]")
    result = calculate_area_capacity(g2, "HUB", ["A1", "A2"])
    print(f"  {result}")
    print("  Expected: 5 (limited by HUB->MID capacity)")
    print()
    
    # Test 3: Flow distribution
    print("Test 3: Flow distribution")
    flow_dist = get_flow_distribution(g, "HUB", ["SINK"])
    for edge, info in flow_dist.items():
        print(f"  {edge[0]} -> {edge[1]}: {info['flow']}/{info['capacity']} ({info['utilization']})")
    
    print("\n=== Tests Complete ===")