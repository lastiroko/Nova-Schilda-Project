"""
Nova Schilda Drone Network Planning Tool
Main entry point - demonstrates all features
"""

import sys
sys.path.insert(0, '.')  # Ensure we can import from current directory

from src.Graph.loader import load_graph_from_json_file
from features.F2 import find_efficient_route, find_all_routes_from_hub, dijkstra
from features.F3 import calculate_delivery_capacity, calculate_area_capacity


def main():
    print("=" * 60)
    print("   Nova Schilda Drone Network Planning Tool")
    print("=" * 60)
    print()
    
    # ========================================
    # STEP 1: Load the graph from JSON file
    # ========================================
    print("Loading network from data/network.json...")
    graph = load_graph_from_json_file("data/network.json")
    
    print(f"  Loaded {graph.node_count()} nodes and {graph.edge_count()} edges")
    print()
    
    # Show what's in the graph
    print("Nodes in network:")
    distributors = graph.get_nodes_by_type("distributor")
    deliveries = graph.get_nodes_by_type("delivery")
    charging = graph.get_nodes_by_type("charging")
    
    print(f"  Distributors (hubs): {distributors}")
    print(f"  Delivery points:     {deliveries}")
    print(f"  Charging stations:   {charging}")
    print()
    
    # ========================================
    # STEP 2: F2 - Find Efficient Routes
    # ========================================
    print("-" * 60)
    print("F2: EFFICIENT FLIGHT ROUTES (Dijkstra's Algorithm)")
    print("-" * 60)
    print()
    
    # Pick a hub (first distributor)
    if distributors:
        hub = distributors[0]
        print(f"Finding routes from hub: {hub}")
        print()
        
        # Find route to each delivery point
        for delivery in deliveries:
            result = find_efficient_route(graph, hub, delivery)
            
            if result['success']:
                path_str = " -> ".join(result['path'])
                print(f"  {hub} to {delivery}:")
                print(f"    Energy cost: {result['cost']}")
                print(f"    Path: {path_str}")
            else:
                print(f"  {hub} to {delivery}: NO PATH FOUND")
            print()
    
    # ========================================
    # STEP 3: F3 - Delivery Capacity (Max Flow)
    # ========================================
    print("-" * 60)
    print("F3: DELIVERY CAPACITY (Edmonds-Karp Max Flow)")
    print("-" * 60)
    print()
    
    if distributors and deliveries:
        hub = distributors[0]
        
        # Calculate capacity to each delivery point
        print(f"Max drone capacity from {hub}:")
        print()
        
        for delivery in deliveries:
            result = calculate_delivery_capacity(graph, hub, delivery)
            print(f"  To {delivery}: {result['max_drones_per_hour']} drones/hour")
        
        print()
        
        # Calculate capacity to entire delivery area
        if len(deliveries) > 1:
            print(f"Total capacity to all delivery points combined:")
            area_result = calculate_area_capacity(graph, hub, deliveries)
            print(f"  {area_result['max_drones_per_hour']} drones/hour to area {deliveries}")
    
    print()
    print("=" * 60)
    print("   Done!")
    print("=" * 60)


# This runs when you execute: python main.py
if __name__ == "__main__":
    main()
