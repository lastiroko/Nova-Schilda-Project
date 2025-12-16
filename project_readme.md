# Planning Tool for Autonomous Drone Delivery Network in Nova Schilda

The city of Nova Schilda is planning to introduce an automated delivery system using autonomous drones. This system is intended to reliably transport packages between distribution centers, charging points, and end customers. To realize this goal, a planning tool is to be developed that centrally manages and optimizes routing, infrastructure, and resource allocation.

The city of Nova commissions you with the development of this planning system.

---

## Functionality of the Tool

The planning tool for the drone network should offer the following functionalities:

### Basic Functions
- **B1**: Import and visualize the drone network
- **B2**: Define no-fly zones
- **B3**: Extend or modify the drone network

### Advanced Functions
- **F1**: Check reachability
- **F2**: Develop a method for determining efficient flight routes
- **F3**: Compute delivery capacity
- **F4**: Assess and improve network resilience
- **F5**: Optimize placement of charging stations for large-scale coverage
- **F6**: Set up a communications infrastructure for drones

---

## Task Description

1. Develop a graph data structure to represent, import/export, and modify the drone network, including charging points, distribution hubs, and delivery locations. **(Basic requirement)**

2. Implement the specified graph algorithms (e.g., Dijkstra, Kruskal, Ford-Fulkerson/Edmonds-Karp, etc.). Use suitable test data (e.g., JSON file). **(Basic requirement)**

3. Implement the described functionalities above. Clearly model each subproblem algorithmically. (Use additional data structures such as heaps, queues, priority queues, or hash maps as needed.)

**Programming Language**: Java or Python

---

## Project Report

### Submission Requirements (per team):
- The complete, well-documented source code (via GitLab)
- Input format for each function, including an example
- A written report (documentation) that includes, for each implemented function, an algorithmic modeling section covering the following points:
  - What type of problem is being addressed?
  - What modeling decisions were made? (e.g., directed/undirected graph, edge weights, states, additional data)
  - Which algorithm was chosen, and why?
  - Which data structures were used for your algorithm, and why?
  - Were any alternative approaches considered?
  - Complexity analysis of the key algorithms

---

## Graph Input

You should be able to read the graph input from a JSON formatted file.

- Each node has an `id` and a `type`.
- Each edge includes a start and end point plus weights if required.

### Example JSON Format

```json
{
  "nodes": [
    {"id": "HUB", "type": "distributor"},
    {"id": "A1", "type": "delivery"},
    {"id": "A2", "type": "delivery"},
    {"id": "CHARGE", "type": "charging"}
  ],
  "edges": [
    {
      "from": "HUB",
      "to": "A2",
      "energy": 15,
      "capacity": 2,
      "bidirectional": false
    },
    {
      "from": "HUB",
      "to": "CHARGE",
      "energy": 5,
      "capacity": 4,
      "bidirectional": true
    },
    {
      "from": "A1",
      "to": "A2",
      "energy": 4,
      "capacity": 1,
      "bidirectional": true
    }
  ]
}
```

---

## Detailed Function Descriptions

### B1: Input Drone Network (from a JSON file)

This function reads in the drone network. The network should contain information about key nodes such as charging stations, distribution hubs, and delivery points, as well as the flight corridors connecting them.

A flight corridor may be usable in only one or in both directions, and energy consumption may differ by direction. Corridors may also be capacity-limited (i.e., only a certain number of drones can use them simultaneously) or even blocked (e.g., temporarily restricted).

---

### B2: Define No-Fly Zones (basic function)

This function allows the creation of temporary or permanent no-fly zones for flight corridors (e.g., due to disruptions or severe weather).

Specific corridors between two network nodes can be marked as restricted.

**Optional Extension:**
It is also possible to restrict an entire area defined by at least three coordinates, effectively creating a polygonal no-fly zone.

---

### B3: Extend and Modify the Drone Network (basic function)

It should be possible to extend the drone network by adding both new flight corridors and new nodes (e.g., buildings or charging stations).

In some cases, the energy cost associated with specific corridors may also need to be adjusted.

**Optional Extension:**
Introduce a distinction between safe, unsafe, and priority flight corridors, for example by assigning different weights or cost values to reflect route preference or risk level.

---

### F1: Check Reachability

This function verifies whether all assigned delivery points in a given drone network are reachable from a distribution hub.

---

### F2: Develop a Method for Determining Efficient Flight Routes

This function enables the calculation of efficient single-delivery routes for drones.

It determines the most efficient path from a distribution hub to a delivery location, taking into account both energy consumption and existing no-fly zones.

**Optional Extension:**
If a drone's energy capacity is insufficient for a direct delivery, it may stop at a charging station en route to recharge and continue the journey.

---

### F3: Calculate Delivery Capacity

This function determines, for a given drone network, how many drones can simultaneously (per hour) deliver from a distribution hub to a specific urban area without exceeding the capacity constraints of the flight corridors.

An urban area typically includes multiple delivery points.

---

### F4: Assess and Improve Network Resilience

Resilience is crucial for the reliability of the drone network.

This function should enable the identification of critical connections within the network.

Specifically, it should help answer questions such as:
- Which flight corridors represent bottlenecks?
- What is the minimum set of corridors whose removal would split the network into disconnected parts?

---

### F5: Optimize Charging Station Placement for Large-Scale Coverage (Optional)

Once the base network is in place, it should be optimized by adding additional charging stations to ensure drones can recharge during flight.

The goal is to place k charging stations in such a way that:
- The average distance to a charging station is minimized, and
- All delivery corridors are well-covered and accessible for recharging.

---

### F6: Communication Infrastructure for Drones

During flight, drones rely on a continuous connection to a central control unit or to each other in order to:
- Receive real-time delivery tasks
- Avoid collisions
- Transmit updates or emergency signals

To support this, the city plans to establish a stable communication network between all fixed drone stations using directional radio links.

The cost of setting up each link varies depending on topography and distance.

This function calculates a communication network that:
- Connects all drone stations, and
- Minimizes the total setup cost