# Nova Schilda Drone Delivery Network - Group 14

Planning tool for autonomous drone delivery system using graph algorithms

## Team Members
- Philip Olaomo
- Rinell Masango
- Michael Njuki

## Project Overview

This project implements a planning system for an autonomous drone delivery network in the fictional city of Nova Schilda. It uses graph algorithms to solve routing, capacity, and network optimization problems.

## Project Structure

```
drone-delivery-network/
 main.py                    # Feature testing runner
 project_readme.md          # Original project requirements
 README.md                  # This file

 src/                       # Core implementation
    Graph/
        graph.py          # Graph data structure (Node, Edge, Graph)
        loader.py         # JSON network loader

 features/                  # Algorithm implementations
    F1.py                 #  Reachability check (BFS)
    F2.py                 #  Efficient routes (Dijkstra)
    F3.py                 #  Delivery capacity (Max Flow)
    F4.py                 # Network resilience (Tarjan's bridges)
    F5.py                 # Charging station optimization (optional)
    F6.py                 # Communication network (MST)

 tests/                     # Unit tests
    test_f1.py            #  Reachability tests
    test_f2.py            #  Dijkstra tests
    test_f3.py            #  Max flow tests

 data/                      # Test networks (JSON)
    README.md             # Data file documentation
    network.json          # Main Nova Schilda network
    simple_network.json   # Basic testing
    disconnected_network.json  # F1 reachability tests
    bottleneck_network.json    # F3 capacity tests
    ...                   # Additional test networks

 docs/                      # Algorithm documentation
    (documentation files)

```

## Quick Start

### Running Feature Tests

```bash
# Run all feature demonstrations
python main.py

# Run full test suite
python -m unittest discover tests/

# Run specific feature tests
python -m unittest tests.test_f1
python -m unittest tests.test_f2
python -m unittest tests.test_f3
```

## Implemented Features

###  F1: Reachability Check
- **Algorithm:** Breadth-First Search (BFS)
- **Purpose:** Verify all delivery points are reachable from distribution hubs
- **Complexity:** O(V + E)

###  F2: Efficient Flight Routes
- **Algorithm:** Dijkstra's Shortest Path
- **Purpose:** Find minimum-energy paths from hubs to delivery locations
- **Complexity:** O((V + E) log V)
- **Features:** Respects no-fly zones, handles directed edges

###  F3: Delivery Capacity
- **Algorithm:** Edmonds-Karp Max Flow
- **Purpose:** Calculate maximum simultaneous drone deliveries
- **Complexity:** O(V  E)
- **Features:** Individual and area capacity analysis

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

## Development Status

**Current Progress:** ~30% Complete

-  Graph data structure
-  JSON loading
-  F1, F2, F3 implemented with tests
-  F4, F6 pending implementation
-  Documentation incomplete
-  No CLI interface yet

## Next Steps

1. Implement F4 (Network Resilience - Tarjan's Algorithm)
2. Implement F6 (Communication Network - Kruskal's MST)
3. Complete algorithm documentation
4. Add interactive CLI menu
5. Network visualization

## Documentation


## Testing

All tests use Python's unittest framework:

```bash
# verbose output
python -m unittest tests.test_f1 -v

# quiet mode
python -m unittest tests.test_f1
```

## Requirements

- Python 3.x
- Standard library only (no external dependencies for core functionality)
