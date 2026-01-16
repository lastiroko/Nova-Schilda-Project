"""
Nova Schilda Drone Network Planning Tool
Feature Testing Runner - Quick verification of all implemented features

Usage:
    python main.py                    # Test with default network.json
    python main.py data/drone_testdata_1.json   # Test with specific file
    python main.py --all              # Test all data files
"""

import sys
import os
sys.path.insert(0, '.')  # ensure we can import from current directory

from src.Graph.loader import load_graph_from_json_file
from features.F1 import check_reachability, check_all_hubs
from features.F2 import find_efficient_route, find_all_routes_from_hub
from features.F3 import calculate_delivery_capacity, calculate_area_capacity
from features.F4 import analyze_resilience
from features.F6 import calculate_infrastructure_cost
from features.F5 import optimize_charging_placement

def print_header(title):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def print_subheader(title):
    """Print a formatted subsection header"""
    print("\n" + "-" * 70)
    print(f"  {title}")
    print("-" * 70)


def test_f1_reachability(graph):
    """Test F1: Reachability Check"""
    print_subheader("F1: REACHABILITY CHECK (BFS)")

    distributors = graph.get_nodes_by_type("distributor")
    deliveries = graph.get_nodes_by_type("delivery")

    if not distributors:
        print("  [SKIP] No distributors found in network")
        return

    for hub in distributors:
        result = check_reachability(graph, hub)

        if result['success']:
            reachable_count = len(result['reachable'])
            unreachable_count = len(result['unreachable'])
            total = reachable_count + unreachable_count

            print(f"\n  Hub: {hub}")
            print(f"    Status: {result['message']}")
            print(f"    Reachable: {reachable_count}/{total} delivery points")

            if result['unreachable']:
                print(f"    WARNING: Cannot reach {result['unreachable']}")
        else:
            print(f"\n  Hub: {hub}")
            print(f"    ERROR: {result['message']}")


def test_f2_routing(graph):
    """Test F2: Efficient Routes"""
    print_subheader("F2: EFFICIENT FLIGHT ROUTES (Dijkstra)")

    distributors = graph.get_nodes_by_type("distributor")
    deliveries = graph.get_nodes_by_type("delivery")

    if not distributors or not deliveries:
        print("  [SKIP] Need at least one hub and one delivery point")
        return

    hub = distributors[0]
    print(f"\n  Finding routes from: {hub}")

    # test a few sample routes
    for delivery in deliveries[:3]:  # limit to first 3 for brevity
        result = find_efficient_route(graph, hub, delivery)

        if result['success']:
            path_str = " -> ".join(result['path'])
            print(f"\n    {delivery}:")
            print(f"      Energy: {result['cost']} units")
            print(f"      Path: {path_str}")
        else:
            print(f"\n    {delivery}: NO PATH")


def test_f3_capacity(graph):
    """Test F3: Delivery Capacity"""
    print_subheader("F3: DELIVERY CAPACITY (Max Flow)")

    distributors = graph.get_nodes_by_type("distributor")
    deliveries = graph.get_nodes_by_type("delivery")

    if not distributors or not deliveries:
        print("  [SKIP] Need at least one hub and one delivery point")
        return

    hub = distributors[0]
    print(f"\n  Calculating capacity from: {hub}")

    # capacity to individual delivery points (sample first 3)
    print(f"\n  Individual delivery capacity:")
    for delivery in deliveries[:3]:
        result = calculate_delivery_capacity(graph, hub, delivery)
        print(f"    {delivery}: {result['max_drones_per_hour']} drones/hour")

    # capacity to entire area
    if len(deliveries) > 1:
        area_result = calculate_area_capacity(graph, hub, deliveries)
        print(f"\n  Total area capacity (all {len(deliveries)} delivery points):")
        print(f"    {area_result['max_drones_per_hour']} drones/hour")


def test_f4_resilience(graph):
    """Test F4: Network Resilience (Bridge Detection)"""
    print_subheader("F4: NETWORK RESILIENCE (Bridge Detection)")

    # Run the analysis
    result = analyze_resilience(graph)

    # Print formatted results
    print(f"\n  Resilience Score: {result['resilience_score']}%")
    print(f"  Critical Bridges Identified: {result['bridge_count']}")

    if result['bridges']:
        print("  WARNING: The following connections are single points of failure:")
        for u, v in result['bridges']:
            print(f"    - Corridor {u} <-> {v}")
    else:
        print("  [OK] Network is highly resilient (no single points of failure).")

def test_f6_infrastructure(graph):
    """Test F6: Communication Infrastructure (MST)"""
    print_subheader("F6: COMMUNICATION INFRASTRUCTURE (Prim's MST)")

    result = calculate_infrastructure_cost(graph)

    print(f"\n  Status: {result['message']}")
    print(f"  Connected Stations: {result['coverage']}")

    if result['is_fully_connected']:
        print("\n  Proposed Cabling Connections (MST):")
        for u, v, cost in result['mst_edges']:
            print(f"    - Link {u} <-> {v} (Cost: {cost})")
    else:
        print("\n  ERROR: Cannot connect all stations. Network is partitioned.")

def test_f5_optimization(graph):
    """Test F5: Optimize Charging Placement"""
    print_subheader("F5: CHARGING STATION OPTIMIZATION")

    # Try to place 1 new station
    k = 1
    print(f"  Attempting to find optimal location for {k} new station(s)...")

    result = optimize_charging_placement(graph, k_stations=k)

    if result['success']:
        print(f"\n  Recommendation: Place new charger at {result['new_placements']}")
        print(f"  Impact:")
        print(f"    - Initial Average Distance: {result['initial_avg_dist']} units")
        print(f"    - Final Average Distance:   {result['final_avg_dist']} units")
        print(f"    - Improvement:              {result['improvement']}%")
    else:
        print(f"  Optimization failed: {result['message']}")


def run_tests_on_file(filepath):
    """Run all feature tests on a single data file."""
    print_header(f"Testing: {filepath}")

    # ========================================
    # Load Network
    # ========================================
    print(f"\n  Loading network from {filepath}...")

    try:
        graph = load_graph_from_json_file(filepath)
        print(f"  [OK] Loaded {graph.node_count()} nodes, {graph.edge_count()} edges")

        # show network composition
        distributors = graph.get_nodes_by_type("distributor")
        deliveries = graph.get_nodes_by_type("delivery")
        charging = graph.get_nodes_by_type("charging")
        relays = graph.get_nodes_by_type("relay")

        print(f"\n  Network composition:")
        print(f"    Hubs: {len(distributors)} {distributors[:5]}{'...' if len(distributors) > 5 else ''}")
        print(f"    Deliveries: {len(deliveries)} {deliveries[:5]}{'...' if len(deliveries) > 5 else ''}")
        print(f"    Charging: {len(charging)} {charging[:5]}{'...' if len(charging) > 5 else ''}")
        if relays:
            print(f"    Relays: {len(relays)} {relays[:5]}{'...' if len(relays) > 5 else ''}")

    except Exception as e:
        print(f"  [ERROR] Loading network: {e}")
        return

    # ========================================
    # Run Feature Tests
    # ========================================
    try:
        test_f1_reachability(graph)
    except Exception as e:
        print(f"\n  [ERROR in F1]: {e}")

    try:
        test_f2_routing(graph)
    except Exception as e:
        print(f"\n  [ERROR in F2]: {e}")

    try:
        test_f3_capacity(graph)
    except Exception as e:
        print(f"\n  [ERROR in F3]: {e}")

    try:
        test_f4_resilience(graph)
    except Exception as e:
        print(f"\n  [ERROR in F4]: {e}")

    try:
        test_f5_optimization(graph)
    except Exception as e:
        print(f"\n  [ERROR in F5]: {e}")

    try:
        test_f6_infrastructure(graph)
    except Exception as e:
        print(f"\n  [ERROR in F6]: {e}")


def main():
    # available test data files
    test_files = [
        "data/network.json",
        "data/drone_testdata_1.json",
        "data/drone_testdata_2.json",
    ]

    # parse command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1]

        if arg == "--all":
            # test all available files
            for filepath in test_files:
                if os.path.exists(filepath):
                    run_tests_on_file(filepath)
                else:
                    print(f"\n  [SKIP] File not found: {filepath}")
        elif arg == "--help" or arg == "-h":
            print(__doc__)
            return
        else:
            # test specific file
            if os.path.exists(arg):
                run_tests_on_file(arg)
            else:
                print(f"  [ERROR] File not found: {arg}")
                return
    else:
        # default: test with professor's first test file
        default_file = "data/drone_testdata_1.json"
        if os.path.exists(default_file):
            run_tests_on_file(default_file)
        else:
            # fallback to original network.json
            run_tests_on_file("data/network.json")

    # ========================================
    # Summary
    # ========================================
    print_header("Testing Complete")
    print("\n  Usage:")
    print("    python main.py                              # Test drone_testdata_1.json")
    print("    python main.py data/drone_testdata_2.json   # Test specific file")
    print("    python main.py --all                        # Test all data files")
    print("\n  To run full test suite:")
    print("    python -m unittest discover tests/")
    print("\n  To test specific feature:")
    print("    python -m unittest tests.test_f1")
    print("    python -m unittest tests.test_f2")
    print("    python -m unittest tests.test_f3")
    print("    python -m unittest tests.test_f4")
    print("    python -m unittest tests.test_f5")
    print("    python -m unittest tests.test_f6")
    print()


if __name__ == "__main__":
    main()
