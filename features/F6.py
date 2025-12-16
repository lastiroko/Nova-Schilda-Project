"""
F6: Communication Infrastructure - Prim's Algorithm (MST)

Calculates the minimum cost to connect all drone stations into a single
communication network.

Algorithm: Prim's Algorithm (Minimum Spanning Tree)
Time Complexity: O(E log V) with Priority Queue
Space Complexity: O(V + E)

Problem Type: Greedy Algorithm / Minimum Spanning Tree
"""

import heapq
import sys
sys.path.append('..')

from src.Graph.graph import Graph

def prim_mst(graph):
    """
    Construct a Minimum Spanning Tree (MST) using Prim's algorithm.

    Args:
        graph (Graph): The drone network

    Returns:
        dict: Result containing:
            - mst_edges: List of edges in the MST [(u, v, cost), ...]
            - total_cost: Sum of weights of all MST edges
            - connected: Boolean, true if all nodes were connected

    How it works:
        1. Start from an arbitrary node.
        2. Maintain a priority queue of edges connected to the MST.
        3. Repeatedly extract the minimum weight edge that connects to an unvisited node.
        4. Add that node to the MST and push its neighbors to the queue.
    """
    if graph.node_count() == 0:
        return {'mst_edges': [], 'total_cost': 0, 'connected': True}

    # Start from the first available node
    start_node = list(graph.nodes.keys())[0]
    
    visited = set([start_node])
    mst_edges = []
    total_cost = 0
    
    # Priority Queue: (cost, from_node, to_node)
    # Initialize with edges from the start node
    edges_pq = []
    for neighbor, edge in graph.get_neighbors(start_node):
        if not edge.restricted:
            # We use 'energy' as the proxy for installation cost
            heapq.heappush(edges_pq, (edge.energy, start_node, neighbor))

    # Main loop: continue until we cover all nodes or run out of edges
    while edges_pq:
        # Get the cheapest edge from the queue
        cost, u, v = heapq.heappop(edges_pq)

        if v in visited:
            continue

        # Add edge to MST
        visited.add(v)
        mst_edges.append((u, v, cost))
        total_cost += cost

        # Add new neighbors to PQ
        for neighbor, edge in graph.get_neighbors(v):
            if neighbor not in visited and not edge.restricted:
                heapq.heappush(edges_pq, (edge.energy, v, neighbor))

    # Check if we connected all nodes
    # (Note: graph.nodes might include isolated nodes that are impossible to reach)
    is_connected = len(visited) == graph.node_count()

    return {
        'mst_edges': mst_edges,
        'total_cost': total_cost,
        'connected': is_connected,
        'nodes_covered': len(visited),
        'total_nodes': graph.node_count()
    }

def calculate_infrastructure_cost(graph):
    """
    F6 Main Function: Calculate communication network cost.

    Args:
        graph (Graph): The drone network

    Returns:
        dict: Report on the communication infrastructure
    """
    result = prim_mst(graph)
    
    status_msg = "Optimization successful" if result['connected'] else "Warning: Graph is disconnected"
    
    return {
        'success': True,
        'total_cost': result['total_cost'],
        'mst_edges': result['mst_edges'],
        'is_fully_connected': result['connected'],
        'coverage': f"{result['nodes_covered']}/{result['total_nodes']} stations",
        'message': f"{status_msg}. Total setup cost: {result['total_cost']} units."
    }