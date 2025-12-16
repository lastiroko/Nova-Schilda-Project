# Quick Reference Guide

**For:** fast lookup of common operations and patterns

---

##  Graph Operations

### Creating & Loading

```python
from src.Graph.graph import Graph
from src.Graph.loader import load_graph_from_json_file

# create empty graph
graph = Graph()

# load from JSON
graph = load_graph_from_json_file("data/network.json")
```

### Adding Elements

```python
# add node
graph.add_node("HUB1", "distributor")  # types: distributor, delivery, charging
graph.add_node("A1", "delivery")
graph.add_node("CHARGE1", "charging")

# add edge (one-way)
graph.add_edge("HUB1", "A1", energy=10, capacity=5, bidirectional=False)

# add edge (two-way)
graph.add_edge("HUB1", "CHARGE1", energy=5, capacity=3, bidirectional=True)

# set no-fly zone
edge = graph.get_edge("HUB1", "A1")
edge.restricted = True
```

### Querying

```python
# check existence
if graph.has_node("HUB1"):
    print("Node exists")

if graph.has_edge("HUB1", "A1"):
    print("Edge exists")

# get nodes by type
hubs = graph.get_nodes_by_type("distributor")
deliveries = graph.get_nodes_by_type("delivery")
charging = graph.get_nodes_by_type("charging")

# get neighbors
for neighbor_id, edge in graph.get_neighbors("HUB1"):
    print(f"{neighbor_id}: energy={edge.energy}, capacity={edge.capacity}")

# get specific edge
edge = graph.get_edge("HUB1", "A1")
if edge:
    print(f"Energy: {edge.energy}")
```

### Removing Elements

```python
# remove edge
graph.remove_edge("HUB1", "A1")

# remove node (also removes all connected edges)
graph.remove_node("A1")
```

### Statistics

```python
node_count = graph.node_count()
edge_count = graph.edge_count()  # counts each direction separately

print(f"Graph: {node_count} nodes, {edge_count} edges")
```

---

##  Common Algorithms

### BFS (Breadth-First Search)

```python
from collections import deque

def bfs(graph, start_id):
    """Visit all reachable nodes from start"""
    visited = {start_id}
    queue = deque([start_id])

    while queue:
        current = queue.popleft()

        # process current node
        print(f"Visiting: {current}")

        # explore neighbors
        for neighbor_id, edge in graph.get_neighbors(current):
            if neighbor_id not in visited and not edge.restricted:
                visited.add(neighbor_id)
                queue.append(neighbor_id)

    return visited
```

### DFS (Depth-First Search)

```python
def dfs(graph, start_id):
    """Visit all reachable nodes from start (recursive)"""
    visited = set()

    def dfs_recursive(node_id):
        visited.add(node_id)
        print(f"Visiting: {node_id}")

        for neighbor_id, edge in graph.get_neighbors(node_id):
            if neighbor_id not in visited and not edge.restricted:
                dfs_recursive(neighbor_id)

    dfs_recursive(start_id)
    return visited
```

### DFS (Iterative with Stack)

```python
def dfs_iterative(graph, start_id):
    """Visit all reachable nodes from start (iterative)"""
    visited = set()
    stack = [start_id]

    while stack:
        current = stack.pop()

        if current in visited:
            continue

        visited.add(current)
        print(f"Visiting: {current}")

        for neighbor_id, edge in graph.get_neighbors(current):
            if neighbor_id not in visited and not edge.restricted:
                stack.append(neighbor_id)

    return visited
```

### Dijkstra's Shortest Path

```python
import heapq

def dijkstra(graph, start_id, target_id):
    """Find shortest path from start to target"""
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0
    previous = {node_id: None for node_id in graph.nodes}
    visited = set()
    pq = [(0, start_id)]

    while pq:
        current_cost, current = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)

        if current == target_id:
            # reconstruct path
            path = []
            node = target_id
            while node is not None:
                path.append(node)
                node = previous[node]
            return current_cost, list(reversed(path))

        for neighbor, edge in graph.get_neighbors(current):
            if edge.restricted or neighbor in visited:
                continue

            new_cost = current_cost + edge.energy
            if new_cost < costs[neighbor]:
                costs[neighbor] = new_cost
                previous[neighbor] = current
                heapq.heappush(pq, (new_cost, neighbor))

    return float('inf'), []
```

---

## Union-Find (for Kruskal's MST)

```python
class UnionFind:
    """Disjoint set data structure for Kruskal's algorithm"""

    def __init__(self, nodes):
        """Initialize with each node in its own set"""
        self.parent = {node: node for node in nodes}
        self.rank = {node: 0 for node in nodes}

    def find(self, x):
        """Find root of x's set (with path compression)"""
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, x, y):
        """
        Merge sets containing x and y.
        Returns True if merged, False if already in same set.
        """
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return False  # already connected (would create cycle)

        # union by rank (attach smaller tree under larger)
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

        return True

# Usage in Kruskal's MST
def kruskals_mst(graph):
    """Find minimum spanning tree using Kruskal's algorithm"""
    edges = []

    # collect all edges with their weights
    for node_id, neighbors in graph.adjacency_list.items():
        for neighbor_id, edge in neighbors:
            edges.append((edge.energy, node_id, neighbor_id))

    # sort by weight
    edges.sort()

    # initialize union-find
    uf = UnionFind(graph.nodes.keys())

    mst_edges = []
    total_cost = 0

    for cost, u, v in edges:
        if uf.union(u, v):  # no cycle created
            mst_edges.append((u, v, cost))
            total_cost += cost

            # stop when we have V-1 edges
            if len(mst_edges) == graph.node_count() - 1:
                break

    return mst_edges, total_cost
```

---

## Bridge Detection (Tarjan's Algorithm)

```python
def find_bridges(graph):
    """Find all bridges (critical edges) in the graph"""

    # initialize
    discovery = {}  # when node was first discovered
    low = {}        # lowest discovery time reachable
    parent = {}     # parent in DFS tree
    bridges = []    # list of bridge edges
    time = [0]      # current time (use list for mutability in nested function)

    def dfs(u):
        """DFS to find bridges"""
        # mark discovered
        discovery[u] = low[u] = time[0]
        time[0] += 1

        for v, edge in graph.get_neighbors(u):
            if edge.restricted:
                continue

            if v not in discovery:
                # v not visited yet
                parent[v] = u
                dfs(v)

                # check if subtree rooted at v has connection back to ancestors of u
                low[u] = min(low[u], low[v])

                # if v can't reach any ancestor of u, (u,v) is a bridge
                if low[v] > discovery[u]:
                    bridges.append((u, v))

            elif v != parent.get(u):
                # back edge (not to parent)
                low[u] = min(low[u], discovery[v])

    # run DFS from all unvisited nodes (handles disconnected components)
    for node_id in graph.nodes:
        if node_id not in discovery:
            parent[node_id] = None
            dfs(node_id)

    return bridges
```

---

## Common Patterns

### Check Reachability (F1)

```python
def check_reachability(graph, hub_id):
    """Check which delivery points are reachable from hub"""
    # BFS to find all reachable nodes
    visited = bfs(graph, hub_id)

    # get all delivery points
    deliveries = graph.get_nodes_by_type('delivery')

    # separate reachable vs unreachable
    reachable = [d for d in deliveries if d in visited]
    unreachable = [d for d in deliveries if d not in visited]

    return {
        'success': True,
        'hub': hub_id,
        'reachable': reachable,
        'unreachable': unreachable,
        'message': f'{len(reachable)}/{len(deliveries)} delivery points reachable'
    }
```

### Find All Routes from Hub (F2 Extension)

```python
def find_all_routes(graph, hub_id):
    """Find optimal routes from hub to all delivery points"""
    routes = {}
    deliveries = graph.get_nodes_by_type('delivery')

    for delivery_id in deliveries:
        cost, path = dijkstra(graph, hub_id, delivery_id)
        routes[delivery_id] = {
            'cost': cost if cost != float('inf') else None,
            'path': path,
            'reachable': cost != float('inf')
        }

    return routes
```

---

## Testing Patterns

### Standalone Test Structure

```python
if __name__ == "__main__":
    print("=== Testing Feature ===\n")

    # create test graph
    g = Graph()
    g.add_node("HUB", "distributor")
    g.add_node("A1", "delivery")
    g.add_node("A2", "delivery")
    g.add_edge("HUB", "A1", energy=10, capacity=5)
    g.add_edge("HUB", "A2", energy=15, capacity=3)

    # test case 1
    print("Test 1: Basic functionality")
    result = my_function(g, "HUB")
    print(f"  Result: {result}")
    print(f"  Expected: {{...}}")
    assert result['success'] == True
    print("  ✓ Passed")
    print()

    # test case 2
    print("Test 2: Edge case")
    result = my_function(g, "INVALID")
    assert result['success'] == False
    print("  ✓ Passed")

    print("\n=== All Tests Passed ===")
```

### Unit Test (unittest framework)

```python
import unittest
from src.Graph.graph import Graph

class TestMyFeature(unittest.TestCase):
    def setUp(self):
        """Create test graph before each test"""
        self.graph = Graph()
        self.graph.add_node("HUB", "distributor")
        self.graph.add_node("A1", "delivery")

    def test_basic_functionality(self):
        """Test basic feature"""
        result = my_function(self.graph, "HUB")
        self.assertTrue(result['success'])

    def test_invalid_input(self):
        """Test with invalid input"""
        result = my_function(self.graph, "INVALID")
        self.assertFalse(result['success'])

if __name__ == '__main__':
    unittest.main()
```

---

## Standard Return Format

```python
def my_feature(graph, params):
    """
    Brief description.

    Args:
        graph (Graph): The drone network
        params: Other parameters

    Returns:
        dict: Result with keys:
            - success (bool): Whether operation succeeded
            - message (str): Human-readable result
            - data (varies): Feature-specific results
    """

    # validate inputs
    if not graph.has_node(params):
        return {
            'success': False,
            'message': f'Node {params} does not exist',
            'error': 'INVALID_NODE'
        }

    # perform operation
    result_data = do_something(graph, params)

    # return result
    return {
        'success': True,
        'message': 'Operation completed successfully',
        'data': result_data
    }
```

---

## Code Style Guide

### Docstrings

```python
def function_name(param1, param2):
    """
    Brief one-line description.

    Args:
        param1 (type): Description of param1
        param2 (type): Description of param2

    Returns:
        type: Description of return value

    How it works:
        1. Step one
        2. Step two
        3. Step three
    """
```

### Comments

```python
# lowercase comment explaining the next line or block
result = some_operation()

# initialize data structures
costs = {}
visited = set()

# main loop
while queue:
    current = queue.popleft()  # get next node to process
```

### File Header

```python
"""
F#: Feature Name - Algorithm Name

Brief description of what this feature does.

Algorithm: Name of primary algorithm
Time Complexity: O(...)
Space Complexity: O(...)

Problem Type: e.g., shortest path, max flow, etc.
"""
```

---

## Complexity Cheat Sheet

| Operation          | Data Structure | Complexity |
| ------------------ | -------------- | ---------- |
| Add to set         | `set`          | O(1)       |
| Check in set       | `set`          | O(1)       |
| Add to dict        | `dict`         | O(1)       |
| Lookup in dict     | `dict`         | O(1)       |
| Append to list     | `list`         | O(1)       |
| Pop from list      | `list`         | O(1)       |
| Heappush           | `heapq`        | O(log n)   |
| Heappop            | `heapq`        | O(log n)   |
| Append to deque    | `deque`        | O(1)       |
| Popleft from deque | `deque`        | O(1)       |
| Sort list          | `list.sort()`  | O(n log n) |

| Algorithm        | Time Complexity | Space Complexity |
| ---------------- | --------------- | ---------------- |
| BFS              | O(V + E)        | O(V)             |
| DFS              | O(V + E)        | O(V)             |
| Dijkstra         | O((V+E) log V)  | O(V)             |
| Bellman-Ford     | O(V \* E)       | O(V)             |
| Edmonds-Karp     | O(V \* E²)      | O(V + E)         |
| Kruskal's MST    | O(E log E)      | O(V)             |
| Prim's MST       | O((V+E) log V)  | O(V)             |
| Tarjan's Bridges | O(V + E)        | O(V)             |

---

## JSON Format Reference

```json
{
  "nodes": [
    {
      "id": "NODE_ID",
      "type": "distributor | delivery | charging"
    }
  ],
  "edges": [
    {
      "from": "FROM_NODE_ID",
      "to": "TO_NODE_ID",
      "energy": 10,
      "capacity": 5,
      "bidirectional": true,
      "restricted": false
    }
  ]
}
```

---

## 🚀 Quick Commands

```bash
# run main demo
python main.py

# run specific feature tests
python features/F2.py
python features/F3.py

# run all tests (when created)
python -m unittest discover tests/

# create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# install dependencies (if needed)
pip install networkx matplotlib
```

---

**For more details, see:**

- [CLAUDE.md](CLAUDE.md) - Full project context
- [PROJECT_GAP_ANALYSIS.md](PROJECT_GAP_ANALYSIS.md) - What's missing
- [REVIEW_SUMMARY.md](REVIEW_SUMMARY.md) - Quick overview

**Happy coding! 🚀**
