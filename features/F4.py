"""
F4: Network Resilience - Bridge Detection & Connectivity Check

Identifies critical flight corridors (bridges) whose removal would
disconnect the network, and checks if the network is already fragmented.

Algorithm: 
1. Tarjan's Bridge-Finding Algorithm (DFS based) for bridges.
2. BFS/DFS for counting connected components.

Time Complexity: O(V + E)
Space Complexity: O(V)

Problem Type: Graph Theory / Connectivity / Bridge Detection
"""

import sys
sys.path.append('..')

from src.Graph.graph import Graph
from collections import deque

def count_connected_components(graph):
    """
    Count the number of disjoint sub-graphs (islands) in the network.
    
    Args:
        graph (Graph): The drone network
        
    Returns:
        int: Number of connected components
    """
    visited = set()
    count = 0
    
    for node_id in graph.nodes:
        if node_id not in visited:
            # Found a new component
            count += 1
            
            # BFS to visit all nodes in this component
            queue = deque([node_id])
            visited.add(node_id)
            
            while queue:
                current = queue.popleft()
                for neighbor, edge in graph.get_neighbors(current):
                    if neighbor not in visited and not edge.restricted:
                        visited.add(neighbor)
                        queue.append(neighbor)
                        
    return count

def find_bridges(graph):
    """
    Find all bridges (critical edges) in the network using Tarjan's Algorithm.

    Args:
        graph (Graph): The drone network

    Returns:
        list: List of tuples (u, v) representing bridge edges.
    """
    discovery = {}
    low = {}
    time = [0]
    bridges = []

    def dfs(u, parent=None):
        discovery[u] = low[u] = time[0]
        time[0] += 1

        for v, edge in graph.get_neighbors(u):
            if v == parent:
                continue
            if edge.restricted:
                continue

            if v in discovery:
                low[u] = min(low[u], discovery[v])
            else:
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if low[v] > discovery[u]:
                    bridges.append((u, v))

    for node_id in graph.nodes:
        if node_id not in discovery:
            dfs(node_id)

    return bridges

def analyze_resilience(graph):
    """
    F4 Main Function: Analyze network resilience.

    Args:
        graph (Graph): The drone network

    Returns:
        dict: Report containing bridges, components, and resilience score
    """
    # 1. Check basic connectivity (Is it already split?)
    num_components = count_connected_components(graph)
    is_connected = num_components == 1
    
    # 2. Find critical bridges
    bridges = find_bridges(graph)
    total_edges = graph.edge_count() // 2
    
    # 3. Calculate Score
    if total_edges == 0:
        resilience_score = 0
    else:
        # Penalize drastically if already disconnected
        penalty_factor = 1.0 if is_connected else 0.5
        base_score = ((total_edges - len(bridges)) / total_edges) * 100
        resilience_score = base_score * penalty_factor

    # 4. Construct Message
    status_parts = []
    if num_components > 1:
        status_parts.append(f"CRITICAL: Network fragmented into {num_components} parts.")
    
    if bridges:
        status_parts.append(f"Found {len(bridges)} single points of failure.")
    else:
        status_parts.append("No single points of failure found.")

    return {
        'success': True,
        'is_connected': is_connected,
        'components': num_components,
        'bridges': bridges,
        'bridge_count': len(bridges),
        'total_edges': total_edges,
        'resilience_score': round(resilience_score, 1),
        'message': " ".join(status_parts)
    }