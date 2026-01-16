"""
F5: Optimize Charging Station Placement - Greedy Facility Location

Places k new charging stations to minimize the average energy cost
for drones to reach a charger.

Calculates the network score (average distance from all delivery/hub nodes to their nearest charger)

Algorithm: Greedy Heuristic (Facility Location)
- Reference: SDI-WS25-FLC-new _L10.pdf (Lecture 10), Slide 23
- Iteratively selects the best location that minimizes total network distance.
- Uses actual graph topology (Dijkstra), not geometric distance.

Time Complexity: O(k * V * (V+E) log V)
Problem Type: Facility Location / Optimization (NP-Hard approximation)
"""

import sys
sys.path.append('..')

from src.Graph.graph import Graph
from src.algorithms.dijkstra import dijkstra


def get_distance_to_nearest_charger(graph: Graph, node_id, charging_stations):
    """
    Find the energy cost to the closest charging station from a given node.
    """
    min_dist = float('inf')

    # Check distance to every charger and take the minimum
    for charger in charging_stations:
        cost, _ = dijkstra(graph, node_id, charger)
        if cost < min_dist:
            min_dist = cost

    return min_dist


def calculate_network_score(graph: Graph, charging_stations):
    """
    Calculate the average distance from all delivery/hub nodes
    to their nearest charging station.

    Metric: Minimize Avg Distance (k-Median objective)
    """
    # We care about coverage for Hubs and Delivery points
    targets = graph.get_nodes_by_type('delivery') + graph.get_nodes_by_type('distributor')

    if not targets:
        return 0

    total_dist = 0
    reachable_count = 0

    for node in targets:
        dist = get_distance_to_nearest_charger(graph, node, charging_stations)
        if dist != float('inf'):
            total_dist += dist
            reachable_count += 1

    # Heuristic for disconnected graphs:
    # If we can't reach everyone, we prioritize reaching MORE people.
    # We return a penalty score if coverage is incomplete.
    coverage_ratio = reachable_count / len(targets)

    if reachable_count == 0:
        return float('inf')

    avg_dist = total_dist / reachable_count

    # If coverage < 100%, add a massive penalty so the algorithm
    # prefers locations that connect more nodes.
    if coverage_ratio < 1.0:
        return avg_dist + (1000 * (1.0 - coverage_ratio))

    return avg_dist


def optimize_charging_placement(graph: Graph, k_stations=1):
    """
    F5 Main Function: Suggest k new charging station locations.

    Args:
        graph (Graph): The drone network
        k_stations (int): Number of new stations to place

    Returns:
        dict: Result containing new locations and improvement stats
    """
    # 1. Identify existing configuration
    current_chargers = set(graph.get_nodes_by_type('charging'))
    potential_sites = [n for n in graph.nodes if n not in current_chargers]

    if len(potential_sites) < k_stations:
        return {
            'success': False,
            'message': 'Not enough empty nodes to place k stations'
        }

    initial_score = calculate_network_score(graph, list(current_chargers))
    newly_added = []

    # 2. Greedy Loop: Add k stations one by one
    # This matches the "Greedy Search" heuristic for FLP
    current_score = initial_score

    for _ in range(k_stations):
        best_candidate = None
        best_new_score = float('inf')

        # Try every potential site
        for candidate in potential_sites:
            # Temporarily add candidate to set
            trial_chargers = list(current_chargers) + newly_added + [candidate]

            # detailed calc
            score = calculate_network_score(graph, trial_chargers)

            # We want to minimize the score
            if score < best_new_score:
                best_new_score = score
                best_candidate = candidate

        # Lock in the best candidate for this round
        if best_candidate:
            newly_added.append(best_candidate)
            potential_sites.remove(best_candidate)
            current_score = best_new_score

    # Calculate improvement stats
    improvement_pct = 0
    if initial_score != float('inf') and initial_score > 0:
        improvement_pct = ((initial_score - current_score) / initial_score) * 100

    return {
        'success': True,
        'new_placements': newly_added,
        'initial_avg_dist': round(initial_score, 1) if initial_score != float('inf') else "Inf",
        'final_avg_dist': round(current_score, 1),
        'improvement': round(improvement_pct, 1),
        'message': f"Recommended adding chargers at: {newly_added}. Improves avg reachability by {improvement_pct:.1f}%."
    }
