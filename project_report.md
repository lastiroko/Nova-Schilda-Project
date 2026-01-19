# Planning Tool for Autonomous Drone Delivery Network in Nova Schilda

**Course:** Data Structures and Algorithms

**Team:** Group 14

- **Members:**
    - Philip Olaomo (2286602)
    - Rinell Masango (2279895)
    - Michael Njuki (2279486)

**Date:** January 2026

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Requirements](#2-project-requirements)
3. [Graph Data Structure](#3-graph-data-structure)
4. [Algorithm Analysis](#4-algorithm-analysis)
   - [F1: Check Reachability](#f1-check-reachability)
   - [F2: Efficient Flight Routes](#f2-efficient-flight-routes)
   - [F3: Delivery Capacity](#f3-delivery-capacity)
   - [F4: Network Resilience](#f4-network-resilience)
   - [F5: Charging Station Optimization](#f5-charging-station-optimization)
   - [F6: Communication Infrastructure](#f6-communication-infrastructure)
5. [Input Format and Examples](#5-input-format-and-examples)
6. [Testing](#6-testing)
7. [Conclusion](#7-conclusion)

---

## 1. Project Overview

The city of Nova Schilda is planning to introduce an automated delivery system using autonomous drones. This system is intended to reliably transport packages between distribution centers, charging points, and end customers. To realize this goal, a planning tool was developed that centrally manages and optimizes routing, infrastructure, and resource allocation.

This report documents the implementation of the planning tool, including detailed algorithmic analysis for each implemented function.

---

## 2. Project Requirements

### Basic Functions

- **B1**: Import and visualize the drone network (Implemented)
- **B2**: Define no-fly zones
- **B3**: Extend or modify the drone network

### B1: Network Visualization

The network visualization is implemented using matplotlib and networkx libraries.

**Files:**

- `src/visualization.py` - Core visualization module
- `visualize.py` - Interactive visualization runner

**How to Run:**

```bash
python visualize.py
```

**Features:**

- Interactive file selection from data/ directory
- Color-coded node types:
  - Red: Distribution hubs
  - Teal: Delivery points
  - Yellow: Charging stations
  - Light green: Relay stations
- Edge visualization with energy cost labels
- Restricted edges (no-fly zones) shown in red
- Automatic layout using spring algorithm when coordinates not provided
- Legend for node types

**Dependencies:**

```bash
pip install matplotlib networkx
```

**Implementation:**
The visualization converts our Graph object to networkx format, then uses matplotlib for rendering. Node positions are taken from x/y coordinates in the JSON file, or computed using spring layout if not specified.

### Advanced Functions

- **F1**: Check reachability
- **F2**: Develop a method for determining efficient flight routes
- **F3**: Compute delivery capacity
- **F4**: Assess and improve network resilience
- **F5**: Optimize placement of charging stations for large-scale coverage (Optional)
- **F6**: Set up a communications infrastructure for drones

---

## 3. Graph Data Structure

### 3.1 Modeling Decision

The drone network is modeled as a **weighted directed graph** using an **adjacency list** representation.

**Why Adjacency List?**

- Drone networks are **sparse graphs** (not every location connects to every other location)
- Space efficient: O(V + E) vs O(V^2) for adjacency matrix
- Efficient neighbor lookup: O(degree of node)
- Easy iteration over neighbors (crucial for BFS, DFS, Dijkstra)

### 3.2 Node Representation

Each node represents a location in the network with the following properties:

```python
class Node:
    id: str          # Unique identifier (e.g., "HUB_CENTRAL")
    type: str        # One of: "distributor", "delivery", "charging"
    x: float         # X coordinate (for visualization)
    y: float         # Y coordinate (for visualization)
```

**Node Types:**

- `distributor`: Distribution hubs where packages originate
- `delivery`: Customer delivery locations (destinations)
- `charging`: Drone charging stations for mid-route recharging

### 3.3 Edge Representation

Each edge represents a flight corridor with the following properties:

```python
class Edge:
    from_node: str      # Source node ID
    to_node: str        # Target node ID
    energy: int         # Energy cost to traverse (weight for shortest path)
    capacity: int       # Maximum simultaneous drones (for max flow)
    bidirectional: bool # If True, drones can fly both directions
    restricted: bool    # If True, this is a no-fly zone
```

**Edge Properties Rationale:**

- `energy`: Represents battery consumption; used by Dijkstra for optimal routing
- `capacity`: Represents airspace limitation; used by max flow for capacity planning
- `bidirectional`: Some corridors may only allow one-way flight
- `restricted`: Enables dynamic no-fly zone management (B2 requirement)

---

## 4. Algorithm Analysis

### F1: Check Reachability

#### 4.1.1 Problem Type

**Graph Traversal / Connectivity Check**

This function verifies whether all assigned delivery points in a given drone network are reachable from a distribution hub.

#### 4.1.2 Modeling Decisions

- **Graph Type:** Directed graph (respects edge direction)
- **Edge Weights:** Not used (reachability is binary: reachable or not)
- **Restricted Edges:** Skipped during traversal (no-fly zones block paths)

#### 4.1.3 Algorithm Choice: Breadth-First Search (BFS)

**Why BFS?**

- Systematically explores all reachable nodes from a source
- Optimal for unweighted reachability (finds the shortest path in terms of edges)
- Simple to implement and understand
- Deterministic traversal order (level-by-level)

**How it works:**

1. Initialize a queue with the starting hub node
2. Mark the hub as visited
3. While the queue is not empty:
   - Dequeue a node
   - For each unvisited neighbor (via non-restricted edge):
     - Mark as visited
     - Enqueue the neighbor
4. After completion, all nodes in the visited set are reachable from the hub

#### 4.1.4 Data Structures Used

| Structure       | Purpose             | Why This Structure                 |
| --------------- | ------------------- | ---------------------------------- |
| `deque` (Queue) | BFS frontier        | O(1) append and popleft operations |
| `set` (visited) | Track visited nodes | O(1) membership testing            |

#### 4.1.5 Complexity Analysis

| Metric | Complexity | Explanation                                       |
| ------ | ---------- | ------------------------------------------------- |
| Time   | O(V + E)   | Each vertex visited once, each edge examined once |
| Space  | O(V)       | Queue and visited set each store at most V nodes  |

Where V = number of nodes, E = number of edges.

#### 4.1.6 Input/Output Example

**Input:**

```python
graph = load_graph_from_json_file("data/network.json")
hub_id = "HUB_CENTRAL"
```

**Output:**

```python
{
    'success': True,
    'hub': 'HUB_CENTRAL',
    'reachable': ['DOWNTOWN_PLAZA', 'TECH_DISTRICT', 'UNIVERSITY_MAIN', 'HARBOR_TERMINAL'],
    'unreachable': [],
    'total_deliveries': 4,
    'reachable_count': 4,
    'all_reachable': True,
    'message': '4/4 delivery points reachable from HUB_CENTRAL'
}
```

---

### F2: Efficient Flight Routes

#### 4.2.1 Problem Type

**Single-Source Shortest Path**

This function enables the calculation of efficient single-delivery routes for drones. It determines the most efficient path from a distribution hub to a delivery location, taking into account both energy consumption and existing no-fly zones.

#### 4.2.2 Modeling Decisions

- **Graph Type:** Directed graph with non-negative edge weights
- **Edge Weights:** Energy cost (always positive)
- **Objective:** Minimize total energy consumption
- **Restricted Edges:** Completely ignored (treated as non-existent)

#### 4.2.3 Algorithm Choice: Dijkstra's Algorithm

**Why Dijkstra?**

- Guarantees optimal solution for graphs with non-negative edge weights
- Energy costs are always positive (drones always consume battery)
- Efficient with priority queue: O((V + E) log V)
- Well-understood and proven correct

**How it works:**

1. Initialize distances: start node = 0, all others = infinity
2. Add start node to priority queue with distance 0
3. While priority queue is not empty:
   - Extract node with minimum distance
   - If this node is the target, we're done
   - For each neighbor (via non-restricted edge):
     - Calculate new distance through current node
     - If shorter than known distance, update and add to queue
4. Reconstruct path by following parent pointers backward

#### 4.2.4 Data Structures Used

| Structure          | Purpose              | Why This Structure              |
| ------------------ | -------------------- | ------------------------------- |
| `heapq` (Min-Heap) | Priority queue       | O(log V) extract-min and insert |
| `dict` (costs)     | Store minimum costs  | O(1) lookup and update          |
| `dict` (previous)  | Path reconstruction  | O(1) parent pointer storage     |
| `set` (visited)    | Skip processed nodes | O(1) membership testing         |

#### 4.2.5 Complexity Analysis

| Metric | Complexity       | Explanation                                                                        |
| ------ | ---------------- | ---------------------------------------------------------------------------------- |
| Time   | O((V + E) log V) | Each vertex extracted once (log V), each edge relaxed once (log V for heap update) |
| Space  | O(V)             | Distance array, parent array, priority queue                                       |

#### 4.2.6 Input/Output Example

**Input:**

```python
graph = load_graph_from_json_file("data/network.json")
hub_id = "HUB_CENTRAL"
delivery_id = "TECH_DISTRICT"
```

**Output:**

```python
{
    'success': True,
    'message': 'Found optimal route with 18 energy',
    'cost': 18,
    'path': ['HUB_CENTRAL', 'DOWNTOWN_PLAZA', 'TECH_DISTRICT']
}
```

---

### F3: Delivery Capacity

#### 4.3.1 Problem Type

**Maximum Flow**

This function determines, for a given drone network, how many drones can simultaneously (per hour) deliver from a distribution hub to a specific urban area without exceeding the capacity constraints of the flight corridors.

#### 4.3.2 Modeling Decisions

- **Graph Type:** Directed graph with edge capacities
- **Edge Weights:** Capacity (maximum simultaneous drones)
- **Source:** Distribution hub
- **Sink:** Single delivery point OR super-sink connected to multiple delivery points (for urban area)
- **Restricted Edges:** Treated as capacity = 0 (no flow allowed)

#### 4.3.3 Algorithm Choice: Edmonds-Karp (Ford-Fulkerson with BFS)

**Why Edmonds-Karp?**

- Polynomial time guarantee: O(V \* E^2)
- BFS ensures shortest augmenting paths (in terms of edges)
- Simpler to implement than more advanced algorithms
- Sufficient for our network sizes

**How it works:**

1. Build residual graph (tracks remaining capacity on each edge)
2. While an augmenting path exists from source to sink:
   - Use BFS to find a path with available capacity
   - Find the bottleneck (minimum capacity) along the path
   - Push flow equal to bottleneck through the path
   - Update residual capacities:
     - Decrease forward edge capacity by flow
     - Increase reverse edge capacity by flow (allows "undoing" decisions)
3. Return total flow pushed

**Key Insight - Reverse Edges:**
Reverse edges are crucial because our first path choice might not be optimal. By adding reverse edges, we can effectively "undo" flow decisions that turn out to be suboptimal.

#### 4.3.4 Data Structures Used

| Structure         | Purpose                  | Why This Structure              |
| ----------------- | ------------------------ | ------------------------------- |
| `dict` (residual) | Residual graph           | O(1) capacity lookup and update |
| `deque` (queue)   | BFS for augmenting paths | O(1) operations                 |
| `dict` (parent)   | Path reconstruction      | O(1) parent pointer storage     |

#### 4.3.5 Complexity Analysis

| Metric | Complexity  | Explanation                                                    |
| ------ | ----------- | -------------------------------------------------------------- |
| Time   | O(V \* E^2) | At most O(V \* E) augmenting paths, each found in O(E) via BFS |
| Space  | O(V + E)    | Residual graph stores edge capacities                          |

#### 4.3.6 Input/Output Example

**Input (Single Delivery):**

```python
graph = load_graph_from_json_file("data/network.json")
hub_id = "HUB_CENTRAL"
delivery_id = "DOWNTOWN_PLAZA"
```

**Output:**

```python
{
    'success': True,
    'hub': 'HUB_CENTRAL',
    'delivery': 'DOWNTOWN_PLAZA',
    'max_drones_per_hour': 4,
    'message': 'Maximum 4 drones can deliver simultaneously from HUB_CENTRAL to DOWNTOWN_PLAZA'
}
```

**Input (Urban Area):**

```python
delivery_ids = ['DOWNTOWN_PLAZA', 'TECH_DISTRICT', 'UNIVERSITY_MAIN']
```

**Output:**

```python
{
    'success': True,
    'hub': 'HUB_CENTRAL',
    'delivery_area': ['DOWNTOWN_PLAZA', 'TECH_DISTRICT', 'UNIVERSITY_MAIN'],
    'max_drones_per_hour': 8,
    'message': 'Maximum 8 drones can deliver to area [...]'
}
```

---

### F4: Network Resilience

#### 4.4.1 Problem Type

**Bridge Detection / Graph Connectivity**

This function enables the identification of critical connections within the network. Specifically, it helps answer questions such as:

- Which flight corridors represent bottlenecks?
- What is the minimum set of corridors whose removal would split the network into disconnected parts?

#### 4.4.2 Modeling Decisions

- **Graph Type:** Undirected graph (bidirectional corridors treated as single edge)
- **Edge Weights:** Not used for bridge detection
- **Output:** List of bridges (edges whose removal disconnects the graph)

#### 4.4.3 Algorithm Choice: Tarjan's Bridge-Finding Algorithm

**Why Tarjan's Algorithm?**

- Optimal time complexity: O(V + E)
- Single DFS pass finds all bridges
- Well-established and proven correct
- Naturally handles disconnected components

**How it works:**

1. Perform DFS traversal, assigning discovery time to each node
2. Track the "low" value for each node (earliest reachable discovery time)
3. An edge (u, v) is a bridge if:
   - v was discovered through u (tree edge)
   - low[v] > discovery[u] (no back edge from v's subtree reaches u or ancestors)

**Key Concept - Discovery and Low Times:**

- `discovery[u]`: When node u was first visited in DFS
- `low[u]`: Minimum discovery time reachable from u's subtree (including back edges)
- If `low[v] > discovery[u]`, the subtree rooted at v has no "escape route" to ancestors, making (u, v) a bridge

#### 4.4.4 Data Structures Used

| Structure          | Purpose             | Why This Structure          |
| ------------------ | ------------------- | --------------------------- |
| `dict` (discovery) | DFS discovery times | O(1) lookup                 |
| `dict` (low)       | Low-link values     | O(1) lookup and update      |
| `list` (bridges)   | Store found bridges | O(1) append                 |
| Recursion stack    | DFS traversal       | Implicit via function calls |

#### 4.4.5 Complexity Analysis

| Metric | Complexity | Explanation                                           |
| ------ | ---------- | ----------------------------------------------------- |
| Time   | O(V + E)   | Single DFS traversal visits each node and edge once   |
| Space  | O(V)       | Discovery/low arrays, recursion stack depth at most V |

#### 4.4.6 Input/Output Example

**Input:**

```python
graph = load_graph_from_json_file("data/network.json")
```

**Output:**

```python
{
    'success': True,
    'is_connected': True,
    'components': 1,
    'bridges': [('CHARGE_NORTH', 'UNIVERSITY_MAIN')],
    'bridge_count': 1,
    'total_edges': 12,
    'resilience_score': 91.7,
    'message': 'Found 1 single points of failure.'
}
```

---

### F5: Charging Station Optimization

#### 4.5.1 Problem Type

**Facility Location Problem (FLP) / k-Median Approximation**

Once the base network is in place, it should be optimized by adding additional charging stations to ensure drones can recharge during flight. The goal is to place k charging stations such that the average distance to a charging station is minimized.

#### 4.5.2 Modeling Decisions

- **Graph Type:** Weighted directed graph (uses actual path distances)
- **Distance Metric:** Shortest path energy cost (via Dijkstra), not Euclidean distance
- **Objective:** Minimize average distance from delivery/hub nodes to nearest charger
- **Existing Infrastructure:** Considers already-placed charging stations

#### 4.5.3 Algorithm Choice: Greedy Facility Location Heuristic

**Why Greedy Heuristic?**

- k-Median is NP-Hard; exact solution infeasible for large networks
- Greedy provides good approximation in practice
- Easy to implement and understand
- Referenced from lecture materials (L10, Slide 23)

**How it works:**

1. Calculate current network score (average distance to nearest charger)
2. For each of k stations to place:
   - Try every candidate location (non-charging nodes)
   - For each candidate, calculate new network score
   - Select the location that minimizes the score
   - Add the selected location to the charger set
3. Report improvement statistics

#### 4.5.4 Data Structures Used

| Structure           | Purpose                   | Why This Structure       |
| ------------------- | ------------------------- | ------------------------ |
| `set` (chargers)    | Current charging stations | O(1) membership testing  |
| `list` (candidates) | Potential new locations   | Iteration over options   |
| Dijkstra calls      | Distance computation      | Accurate graph distances |

#### 4.5.5 Complexity Analysis

| Metric | Complexity             | Explanation                                                               |
| ------ | ---------------------- | ------------------------------------------------------------------------- |
| Time   | O(k _ V _ (V+E) log V) | For each of k stations, try V candidates, each requiring V Dijkstra calls |
| Space  | O(V)                   | Distance arrays for Dijkstra                                              |

Note: This is expensive but acceptable for small k and moderate network sizes.

#### 4.5.6 Input/Output Example

**Input:**

```python
graph = load_graph_from_json_file("data/network.json")
k_stations = 1
```

**Output:**

```python
{
    'success': True,
    'new_placements': ['TECH_DISTRICT'],
    'initial_avg_dist': 25.3,
    'final_avg_dist': 18.7,
    'improvement': 26.1,
    'message': 'Recommended adding chargers at: [TECH_DISTRICT]. Improves avg reachability by 26.1%.'
}
```

---

### F6: Communication Infrastructure

#### 4.6.1 Problem Type

**Minimum Spanning Tree (MST)**

During flight, drones rely on a continuous connection to a central control unit or to each other. The city plans to establish a stable communication network between all fixed drone stations using directional radio links. This function calculates a communication network that connects all drone stations and minimizes the total setup cost.

#### 4.6.2 Modeling Decisions

- **Graph Type:** Undirected weighted graph
- **Edge Weights:** Energy cost (proxy for installation cost based on distance/topology)
- **Objective:** Connect all nodes with minimum total edge weight
- **Restricted Edges:** Skipped (cannot install communication link through no-fly zone)

#### 4.6.3 Algorithm Choice: Prim's Algorithm

**Why Prim's?**

- Optimal for dense graphs and single MST computation
- Natural fit with priority queue (similar to Dijkstra)
- O(E log V) with binary heap
- Straightforward implementation

**How it works:**

1. Start from an arbitrary node; add it to the MST
2. Add all edges from this node to the priority queue
3. While there are unvisited nodes:
   - Extract minimum-weight edge from priority queue
   - If the target node is already in MST, skip (avoid cycles)
   - Otherwise, add the edge to MST and the node to visited set
   - Push all edges from the new node to the priority queue
4. Return MST edges and total cost

#### 4.6.4 Data Structures Used

| Structure          | Purpose                  | Why This Structure      |
| ------------------ | ------------------------ | ----------------------- |
| `heapq` (Min-Heap) | Priority queue for edges | O(log E) extract-min    |
| `set` (visited)    | Track nodes in MST       | O(1) membership testing |
| `list` (mst_edges) | Store MST edges          | O(1) append             |

#### 4.6.5 Complexity Analysis

| Metric | Complexity | Explanation                                 |
| ------ | ---------- | ------------------------------------------- |
| Time   | O(E log V) | Each edge inserted/extracted from heap once |
| Space  | O(V + E)   | Priority queue, visited set, MST edge list  |

#### 4.6.6 Input/Output Example

**Input:**

```python
graph = load_graph_from_json_file("data/network.json")
```

**Output:**

```python
{
    'success': True,
    'total_cost': 98,
    'mst_edges': [
        ('HUB_CENTRAL', 'DOWNTOWN_PLAZA', 12),
        ('DOWNTOWN_PLAZA', 'CHARGE_SOUTH', 8),
        ('DOWNTOWN_PLAZA', 'TECH_DISTRICT', 6),
        ('TECH_DISTRICT', 'CHARGE_NORTH', 10),
        ('CHARGE_NORTH', 'UNIVERSITY_MAIN', 14),
        ('HUB_CENTRAL', 'HUB_HARBOR', 20),
        ('HUB_HARBOR', 'HARBOR_TERMINAL', 15),
        ('HUB_HARBOR', 'CHARGE_HARBOR', 13)
    ],
    'is_fully_connected': True,
    'coverage': '9/9 stations',
    'message': 'Optimization successful. Total setup cost: 98 units.'
}
```

---

## 5. Input Format and Examples

### 5.1 JSON Network Format

The drone network is imported from JSON files with the following structure:

```json
{
  "nodes": [
    { "id": "HUB_CENTRAL", "type": "distributor", "x": 0, "y": 0 },
    { "id": "DOWNTOWN_PLAZA", "type": "delivery", "x": 20, "y": 15 },
    { "id": "TECH_DISTRICT", "type": "delivery", "x": 35, "y": 25 },
    { "id": "CHARGE_NORTH", "type": "charging", "x": 15, "y": 60 }
  ],
  "edges": [
    {
      "from": "HUB_CENTRAL",
      "to": "DOWNTOWN_PLAZA",
      "energy": 12,
      "capacity": 4,
      "bidirectional": true,
      "restricted": false
    },
    {
      "from": "DOWNTOWN_PLAZA",
      "to": "TECH_DISTRICT",
      "energy": 6,
      "capacity": 3,
      "bidirectional": true,
      "restricted": false
    }
  ]
}
```

### 5.2 Node Properties

| Property | Type   | Description                                   |
| -------- | ------ | --------------------------------------------- |
| `id`     | string | Unique identifier for the node                |
| `type`   | string | One of: "distributor", "delivery", "charging" |
| `x`      | number | X coordinate (for visualization)              |
| `y`      | number | Y coordinate (for visualization)              |

### 5.3 Edge Properties

| Property        | Type    | Description                               |
| --------------- | ------- | ----------------------------------------- |
| `from`          | string  | Source node ID                            |
| `to`            | string  | Target node ID                            |
| `energy`        | number  | Energy cost to traverse (battery units)   |
| `capacity`      | number  | Maximum simultaneous drones               |
| `bidirectional` | boolean | If true, creates edges in both directions |
| `restricted`    | boolean | If true, marks as no-fly zone             |

### 5.4 Test Data Files

| File                        | Purpose       | Description                        |
| --------------------------- | ------------- | ---------------------------------- |
| `network.json`              | Main network  | 9 nodes, full Nova Schilda network |
| `simple_network.json`       | Basic testing | 6 nodes, all connected             |
| `disconnected_network.json` | F1 testing    | 9 nodes in 2 components            |
| `bottleneck_network.json`   | F3 testing    | Contains capacity=1 edges          |

---

## 6. Testing

### 6.1 Test Framework

All tests use Python's built-in `unittest` framework.

### 6.2 Test Coverage

| Feature | Test File  | Test Count | Description                                     |
| ------- | ---------- | ---------- | ----------------------------------------------- |
| F1      | test_f1.py | 8 methods  | Reachability from hubs, disconnected graphs     |
| F2      | test_f2.py | 9 classes  | Shortest paths, no-fly zones, unreachable nodes |
| F3      | test_f3.py | 10 classes | Single/area capacity, bottlenecks               |
| F4      | test_f4.py | Multiple   | Bridge detection, connectivity                  |
| F5      | test_f5.py | Multiple   | Placement optimization                          |
| F6      | test_f6.py | Multiple   | MST construction, cost calculation              |

### 6.3 Running Tests

```bash
# Run all tests
python -m unittest discover tests/

# Run all tests with verbose output
python -m unittest discover tests/ -v

# Run specific feature tests
python -m unittest tests.test_f1 -v
python -m unittest tests.test_f2 -v
python -m unittest tests.test_f3 -v
python -m unittest tests.test_f4 -v
python -m unittest tests.test_f5 -v
python -m unittest tests.test_f6 -v

# Quick feature demonstration
python main.py
```

---

## 7. Conclusion

### 7.1 Summary

This project successfully implements a planning tool for the Nova Schilda autonomous drone delivery network. All six advanced functions (F1-F6) have been implemented using appropriate graph algorithms:

| Function | Algorithm    | Purpose                                   |
| -------- | ------------ | ----------------------------------------- |
| F1       | BFS          | Verify delivery point reachability        |
| F2       | Dijkstra     | Find energy-efficient flight routes       |
| F3       | Edmonds-Karp | Calculate delivery capacity               |
| F4       | Tarjan       | Identify critical network connections     |
| F5       | Greedy FLP   | Optimize charging station placement       |
| F6       | Prim         | Design minimum-cost communication network |

### 7.2 Algorithm Selection Rationale

Each algorithm was selected based on:

1. **Problem fit**: Algorithm solves the exact problem type
2. **Optimality**: Guarantees optimal solution (or good approximation for NP-Hard problems)
3. **Efficiency**: Acceptable time complexity for expected network sizes
4. **Simplicity**: Easier to implement, test, and maintain

### 7.3 Key Design Decisions

1. **Adjacency List Representation**: Chosen for space efficiency on sparse drone networks
2. **Shared Algorithm Module**: Common algorithms (BFS, Dijkstra) extracted to reduce code duplication
3. **Comprehensive Testing**: Each feature has dedicated test suite with edge cases
4. **Clean Interface**: Each function returns structured dictionary with success status and human-readable message

### 7.4 Complexity Summary

| Algorithm         | Time                   | Space    |
| ----------------- | ---------------------- | -------- |
| BFS (F1, F4)      | O(V + E)               | O(V)     |
| Dijkstra (F2, F5) | O((V+E) log V)         | O(V)     |
| Edmonds-Karp (F3) | O(V \* E^2)            | O(V + E) |
| Tarjan (F4)       | O(V + E)               | O(V)     |
| Greedy FLP (F5)   | O(k _ V _ (V+E) log V) | O(V)     |
| Prim (F6)         | O(E log V)             | O(V + E) |

---

**End of Project Report**
