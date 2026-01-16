# Nova Schilda Drone Delivery Network - Group 14

Planning tool for autonomous drone delivery system using graph algorithms.

## Team Members
- Philip Olaomo
- Rinell Masango
- Michael Njuki

## Project Overview

This project implements a planning system for an autonomous drone delivery network in the fictional city of Nova Schilda. It uses graph algorithms to solve routing, capacity, and network optimization problems for drone-based package delivery.

The system models the city as a weighted graph where:
- **Nodes** represent locations (distribution hubs, delivery points, charging stations)
- **Edges** represent flight corridors with energy costs and capacity limits

## Project Structure

```
drone-delivery-network/
    main.py                     # Feature demonstration runner
    project_report.md           # Project report with algorithm analysis
    README.md                   # This file

    src/                        # Core implementation
        Graph/
            graph.py            # Graph data structure (Node, Edge, Graph)
            loader.py           # JSON network loader
        algorithms/
            __init__.py         # Module exports
            bfs.py              # BFS implementations
            dijkstra.py         # Dijkstra's shortest path

    features/                   # Algorithm implementations
        F1.py                   # Reachability check (BFS)
        F2.py                   # Efficient routes (Dijkstra)
        F3.py                   # Delivery capacity (Max Flow)
        F4.py                   # Network resilience (Bridge Detection)
        F5.py                   # Charging optimization (Facility Location)
        F6.py                   # Communication network (MST)

    tests/                      # Unit tests
        test_f1.py              # Reachability tests
        test_f2.py              # Dijkstra tests
        test_f3.py              # Max flow tests
        test_f4.py              # Bridge detection tests
        test_f5.py              # Charging optimization tests
        test_f6.py              # MST tests

    data/                       # Test networks (JSON)
        README.md               # Data file documentation
        network.json            # Main Nova Schilda network
        simple_network.json     # Basic testing network
        disconnected_network.json   # F1 reachability tests
        bottleneck_network.json     # F3 capacity tests
```

## Quick Start

### Running Feature Demonstrations

```bash
# Run all feature demonstrations
python main.py

# Run full test suite
python -m unittest discover tests/

# Run specific feature tests
python -m unittest tests.test_f1 -v
python -m unittest tests.test_f2 -v
python -m unittest tests.test_f3 -v
python -m unittest tests.test_f4 -v
python -m unittest tests.test_f5 -v
python -m unittest tests.test_f6 -v
```

## Implemented Features

### F1: Reachability Check
- **Algorithm:** Breadth-First Search (BFS)
- **Purpose:** Verify all delivery points are reachable from distribution hubs
- **Complexity:** O(V + E)
- **Data Structures:** Queue (deque), visited set

### F2: Efficient Flight Routes
- **Algorithm:** Dijkstra's Shortest Path
- **Purpose:** Find minimum-energy paths from hubs to delivery locations
- **Complexity:** O((V + E) log V)
- **Data Structures:** Min-heap (priority queue), distance dictionary
- **Features:** Respects no-fly zones, handles directed edges

### F3: Delivery Capacity
- **Algorithm:** Edmonds-Karp (Ford-Fulkerson with BFS)
- **Purpose:** Calculate maximum simultaneous drone deliveries
- **Complexity:** O(V * E^2)
- **Data Structures:** Residual graph (dict of dicts), BFS queue
- **Features:** Individual and area capacity analysis

### F4: Network Resilience
- **Algorithm:** Tarjan's Bridge-Finding Algorithm
- **Purpose:** Identify critical connections (bridges) whose failure disconnects the network
- **Complexity:** O(V + E)
- **Data Structures:** Discovery/low arrays, DFS stack
- **Features:** Connectivity check, resilience scoring

### F5: Charging Station Optimization
- **Algorithm:** Greedy Facility Location Heuristic
- **Purpose:** Suggest optimal locations for new charging stations
- **Complexity:** O(k * V * (V+E) log V)
- **Data Structures:** Distance calculations via Dijkstra
- **Features:** Minimizes average distance to nearest charger

### F6: Communication Infrastructure
- **Algorithm:** Prim's Minimum Spanning Tree
- **Purpose:** Calculate minimum-cost network connecting all stations
- **Complexity:** O(E log V)
- **Data Structures:** Min-heap (priority queue), visited set
- **Features:** Full connectivity check, edge-by-edge cost breakdown

## Network Data Format

Networks are defined in JSON with nodes and edges:

```json
{
  "nodes": [
    {"id": "HUB_CENTRAL", "type": "distributor", "x": 0, "y": 0},
    {"id": "DOWNTOWN_PLAZA", "type": "delivery", "x": 20, "y": 15},
    {"id": "CHARGE_NORTH", "type": "charging", "x": 15, "y": 60}
  ],
  "edges": [
    {
      "from": "HUB_CENTRAL",
      "to": "DOWNTOWN_PLAZA",
      "energy": 12,
      "capacity": 4,
      "bidirectional": true,
      "restricted": false
    }
  ]
}
```

### Node Types
- `distributor`: Distribution hubs where packages originate
- `delivery`: Customer delivery locations
- `charging`: Drone charging stations

### Edge Properties
- `energy`: Energy cost to traverse (used by Dijkstra)
- `capacity`: Maximum simultaneous drones (used by Max Flow)
- `bidirectional`: Whether drones can fly both directions
- `restricted`: No-fly zone flag (edges are skipped by algorithms)

## Algorithm Summary

| Feature | Algorithm | Problem Type | Time | Space |
|---------|-----------|--------------|------|-------|
| F1 | BFS | Graph Traversal | O(V+E) | O(V) |
| F2 | Dijkstra | Shortest Path | O((V+E) log V) | O(V) |
| F3 | Edmonds-Karp | Max Flow | O(V*E^2) | O(V+E) |
| F4 | Tarjan | Bridge Detection | O(V+E) | O(V) |
| F5 | Greedy FLP | Facility Location | O(k*V*(V+E) log V) | O(V) |
| F6 | Prim | MST | O(E log V) | O(V+E) |

## Testing

All tests use Python's unittest framework:

```bash
# Run all tests with verbose output
python -m unittest discover tests/ -v

# Run specific feature tests
python -m unittest tests.test_f1 -v

# Quick feature verification
python main.py
```

## Requirements

- Python 3.x
- Standard library only (no external dependencies)

## Documentation

- `project_report.md` - Complete project report with algorithm analysis
- `data/README.md` - Documentation of test data files
- Source code includes detailed docstrings and inline comments
