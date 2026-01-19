# Test Data Files Documentation

This directory contains JSON files defining various drone delivery networks for testing.

## Files Overview

### network.json

**Purpose:** Main comprehensive Nova Schilda network

**Structure:**

- 9 nodes (2 hubs, 4 deliveries, 3 charging stations)
- Multiple edges with varying capacities and energy costs
- Contains both bidirectional and unidirectional corridors
- One restricted (no-fly) corridor for testing

**Node Names (Thematic):**

- Hubs: `HUB_CENTRAL`, `HUB_HARBOR`
- Deliveries: `DOWNTOWN_PLAZA`, `TECH_DISTRICT`, `UNIVERSITY_MAIN`, `HARBOR_TERMINAL`
- Charging: `CHARGE_NORTH`, `CHARGE_SOUTH`, `CHARGE_HARBOR`

**Use Cases:**

- Primary testing network for all features
- Demonstrates multi-hub scenarios
- Tests no-fly zone handling
- Complex path finding scenarios

**Expected Results:**

- Both hubs should reach all delivery points
- HUB_CENTRAL serves downtown/university areas
- HUB_HARBOR serves harbor/tech district
- Contains bottleneck edges (capacity 1 and 2)
- One restricted corridor (TECH_DISTRICT ↔ CHARGE_SOUTH)

---

### simple_network.json

**Purpose:** Basic testing, default network for development

**Structure:**

- 6 nodes (1 hub, 3 deliveries, 2 charging stations)
- 6 edges (all bidirectional except CHARGE2→A3)

**Use Cases:**

- Basic functionality testing
- Unit test verification
- Demo purposes

**Expected Results:**

- All nodes reachable from HUB1
- Max flow from HUB1 to A3: 2 drones/hour (bottleneck at CHARGE2→A3)
- Connected graph with potential bridges

---

### medium_network.json

**Purpose:** More realistic testing with multiple hubs

**Structure:**

- 12 nodes (2 hubs, 7 deliveries, 3 charging stations)
- 17 edges (all bidirectional)

**Use Cases:**

- Testing multi-hub scenarios
- Performance testing
- Route comparison between hubs

**Expected Results:**

- HUB1 serves west side (A1-A4)
- HUB2 serves east side (B1, B2, A5)
- Good connectivity through charging station network

---

### disconnected_network.json

**Purpose:** Test handling of disconnected components

**Structure:**

- 9 nodes in 2 separate components
- Component 1: HUB1, A1, A2, A3, CHARGE1
- Component 2: ISOLATED_HUB, ISO_A1, ISO_A2, ISO_CHARGE

**Use Cases:**

- F1 reachability (some nodes unreachable)
- F3 max flow (0 flow between components)
- F4 resilience (separate components)
- F6 MST (partial tree only)

**Expected Results:**

- HUB1 cannot reach ISO\_\* nodes
- ISOLATED_HUB cannot reach A\* nodes
- Graph is NOT connected
- MST will fail or return partial result

---

### bottleneck_test.json

**Purpose:** Test capacity constraints and bottleneck identification

**Structure:**

- 7 nodes
- Contains edges with capacity=1 (obvious bottlenecks)
- CHARGE1→A2: capacity 1
- CHARGE2→A4: capacity 1 (one-way)

**Use Cases:**

- F3 capacity analysis
- Bottleneck identification
- Max flow limitations

**Expected Results:**

- Max flow to A2 limited by capacity-1 edge
- Max flow to A4 = 1 (single bottleneck edge)
- Clear bottleneck identification in reports

---

### resilience_test.json

**Purpose:** Test bridge detection and resilience scoring

**Structure:**

- 7 nodes in a linear chain (no redundant paths)
- All edges are bridges (removing any disconnects the graph)

**Use Cases:**

- F4 bridge detection (all edges are bridges)
- Resilience scoring (low score expected)
- Redundancy suggestions

**Expected Results:**

- All 6 edges identified as bridges
- Resilience score: LOW
- Recommendations to add redundant paths

---

## How to Use

### Loading Networks

```python
from network_manager import load_network_from_json

# load specific network
graph = load_network_from_json("../data/medium_network.json")

# in main.py CLI, use option 1 and enter path
```

### Testing Different Scenarios

1. **Reachability (F1):** Use `disconnected_network.json`
2. **Efficient Routes (F2):** Use `medium_network.json` for complex paths
3. **Capacity (F3):** Use `bottleneck_test.json` to see constraints
4. **Resilience (F4):** Use `resilience_test.json` for bridge detection

---

## Network Visualization Guide

Node types:

- `distributor` - Distribution hub (starting point for deliveries)
- `delivery` - Delivery destination
- `charging` - Charging station for drone batteries

Edge properties:

- `energy` - Energy cost to traverse corridor
- `capacity` - Max simultaneous drones
- `bidirectional` - Can fly both directions
- `restricted` - No-fly zone (temporarily blocked)

---

## Creating New Test Networks

JSON format:

```json
{
  "nodes": [{ "id": "NODE_ID", "type": "distributor|delivery|charging" }],
  "edges": [
    {
      "from": "NODE_ID",
      "to": "NODE_ID",
      "energy": 10,
      "capacity": 5,
      "bidirectional": true,
      "restricted": false
    }
  ]
}
```

Tips:

- node IDs should be unique strings
- edges reference node IDs that must exist
- energy/capacity should be positive integers
- use bidirectional=true for most corridors
- use restricted=true to test no-fly zones


# Professors test data
drone_testdata_1 and 2 were added from moodle and can be used when visualizing via python visualize.py