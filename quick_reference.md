# Exam Quick Reference Guide
## Nova Schilda Drone Delivery Network

**Purpose:** Comprehensive exam preparation covering all data structures and algorithms in the project.

---

## Table of Contents

0. [Network Visualization](#0-network-visualization)
1. [Project Algorithm Map](#1-project-algorithm-map)
2. [Queue (FIFO)](#2-queue-fifo)
3. [Stack (LIFO)](#3-stack-lifo)
4. [Heap / Priority Queue](#4-heap--priority-queue)
5. [Hash Table (Dictionary & Set)](#5-hash-table-dictionary--set)
6. [Graph (Adjacency List)](#6-graph-adjacency-list)
7. [Union-Find (Disjoint Set)](#7-union-find-disjoint-set)
8. [BFS (Breadth-First Search)](#8-bfs-breadth-first-search)
9. [DFS (Depth-First Search)](#9-dfs-depth-first-search)
10. [Dijkstra's Algorithm](#10-dijkstras-algorithm)
11. [Max Flow (Edmonds-Karp)](#11-max-flow-edmonds-karp)
12. [Minimum Spanning Tree](#12-minimum-spanning-tree)
13. [Bridge Detection (Tarjan)](#13-bridge-detection-tarjan)
14. [Greedy Algorithms](#14-greedy-algorithms)
15. [Complexity Summary Tables](#15-complexity-summary-tables)

---

## 0. Network Visualization

**Run visualization:**
```bash
python visualize.py
```

**Dependencies:**
```bash
pip install matplotlib networkx
```

**Files:**
- `visualize.py` - Interactive runner (select network files from menu)
- `src/visualization.py` - Core module (drawing functions)

**Color Scheme:**
| Node Type | Color |
|-----------|-------|
| Distributor (hub) | Red (#FF6B6B) |
| Delivery | Teal (#4ECDC4) |
| Charging | Yellow (#FFE66D) |
| Relay | Light Green (#95E1D3) |
| Restricted Edge | Red (#FF0000) |
| Normal Edge | Light Gray (#CCCCCC) |

**How It Works:**
1. Converts Graph object to networkx DiGraph
2. Uses node x/y coordinates for positioning (falls back to spring layout)
3. Draws edges with energy cost labels
4. Displays legend for node types

---

## 1. Project Algorithm Map

| Feature | File | Algorithm | ADT Used | Concrete Structure |
|---------|------|-----------|----------|-------------------|
| F1: Reachability | `features/F1.py` | BFS | Queue, Set | `deque`, `set` |
| F2: Shortest Path | `features/F2.py` | Dijkstra | Priority Queue, Map | `heapq`, `dict` |
| F3: Max Flow | `features/F3.py` | Edmonds-Karp | Queue, Map | `deque`, `dict` |
| F4: Bridges | `features/F4.py` | Tarjan's DFS | Stack (implicit), Map | recursion, `dict` |
| F5: Facility Location | `features/F5.py` | Greedy + Dijkstra | Priority Queue | `heapq` |
| F6: MST | `features/F6.py` | Prim's | Priority Queue, Set | `heapq`, `set` |

**Shared Algorithms Module:** `src/algorithms/`
- `bfs.py`: `bfs_reachable()`, `bfs_find_path()` - used by F1, F3, F4
- `dijkstra.py`: `dijkstra()`, `reconstruct_path()` - used by F2, F5

---

## 2. Queue (FIFO)

### Abstract Data Type (ADT)

**Definition:** A collection where elements are added at the rear (enqueue) and removed from the front (dequeue). First-In-First-Out ordering.

**Core Operations:**
| Operation | Description |
|-----------|-------------|
| `enqueue(item)` | Add item to rear |
| `dequeue()` | Remove and return front item |
| `front()` / `peek()` | View front item without removing |
| `isEmpty()` | Check if queue is empty |
| `size()` | Return number of elements |

### Concrete Implementation: Python `deque`

```python
from collections import deque

queue = deque()           # create empty queue
queue.append(item)        # enqueue - O(1)
item = queue.popleft()    # dequeue - O(1)
front = queue[0]          # peek - O(1)
is_empty = len(queue) == 0
```

### Why `deque` Not `list`?

| Operation | `list` | `deque` |
|-----------|--------|---------|
| `append()` (rear) | O(1) amortized | O(1) |
| `pop(0)` / `popleft()` | **O(n)** - shifts all elements | **O(1)** |

**Key insight:** `list.pop(0)` is O(n) because every element must shift left by one index. `deque` uses a doubly-linked list internally, so both ends are O(1).

### How Deque Works Internally

```
Doubly-linked list structure:

    None <- [A] <-> [B] <-> [C] <-> [D] -> None
             ^                       ^
           head                    tail
           (front)                (rear)

enqueue(E): Add at tail - O(1)
    None <- [A] <-> [B] <-> [C] <-> [D] <-> [E] -> None

dequeue(): Remove from head - O(1)
    None <- [B] <-> [C] <-> [D] <-> [E] -> None
    returns: A
```

### Used In Project

**File:** `src/algorithms/bfs.py`
```python
from collections import deque

def bfs_reachable(graph, start_id):
    visited = {start_id}
    queue = deque([start_id])    # initialize with start node

    while queue:
        current = queue.popleft()  # dequeue front - O(1)

        for neighbor_id, edge in graph.get_neighbors(current):
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                queue.append(neighbor_id)  # enqueue at rear - O(1)

    return visited
```

### Complexity Analysis

| Operation | Time | Space |
|-----------|------|-------|
| Enqueue | O(1) | - |
| Dequeue | O(1) | - |
| Peek | O(1) | - |
| BFS using queue | O(V + E) | O(V) - queue holds at most V nodes |

### Quirks and Edge Cases

1. **Empty deque:** `popleft()` on empty deque raises `IndexError`
2. **Thread safety:** `deque` is NOT thread-safe for concurrent access
3. **Memory:** Each node has overhead for prev/next pointers (more than array)

### Worst Case Scenario

In BFS, the queue can hold all nodes at a single "level" of the graph. In a star graph (one central node connected to all others), after visiting the center, all V-1 neighbors are added to the queue at once.

```
Star graph:     Queue after visiting center:
    B               [B, C, D, E]  <- O(V) space
   /
A-C
   \
    D
   /
  E
```

---

## 3. Stack (LIFO)

### Abstract Data Type (ADT)

**Definition:** A collection where elements are added and removed from the same end (top). Last-In-First-Out ordering.

**Core Operations:**
| Operation | Description |
|-----------|-------------|
| `push(item)` | Add item to top |
| `pop()` | Remove and return top item |
| `top()` / `peek()` | View top item without removing |
| `isEmpty()` | Check if stack is empty |

### Concrete Implementation: Python `list`

```python
stack = []               # create empty stack
stack.append(item)       # push - O(1) amortized
item = stack.pop()       # pop - O(1)
top = stack[-1]          # peek - O(1)
is_empty = len(stack) == 0
```

### How List-Based Stack Works

```
Array-based stack:

push(A): [A]
push(B): [A, B]
push(C): [A, B, C]
              ^
            top (index -1)

pop(): returns C, stack becomes [A, B]
pop(): returns B, stack becomes [A]
```

**Why O(1)?** Python lists are dynamic arrays. Adding/removing from the end doesn't require shifting elements.

### Implicit Stack: Recursion

In DFS and Tarjan's algorithm, the call stack acts as an implicit stack:

```python
def dfs(node):
    visit(node)
    for neighbor in get_neighbors(node):
        dfs(neighbor)  # recursive call pushes to call stack
    # function returns = pop from call stack
```

**Call stack during DFS traversal:**
```
dfs(A) calls dfs(B)
dfs(B) calls dfs(C)

Call stack:        Implicit order:
| dfs(C) |  <- top    C entered last
| dfs(B) |            B entered second
| dfs(A) |  <- bottom A entered first

When dfs(C) returns, C is "popped"
```

### Used In Project

**File:** `features/F4.py` (Tarjan's algorithm uses recursive DFS)
```python
def find_bridges(graph):
    discovery = {}
    low = {}
    time = [0]
    bridges = []

    def dfs(u, parent=None):      # recursive = implicit stack (implicit: the call stack the language/runtime maintains for function calls)
        discovery[u] = low[u] = time[0]
        time[0] += 1

        for v, edge in graph.get_neighbors(u):
            if v == parent:
                continue
            if v in discovery:
                low[u] = min(low[u], discovery[v])
            else:
                dfs(v, u)         # push v onto implicit stack
                low[u] = min(low[u], low[v])
                if low[v] > discovery[u]:
                    bridges.append((u, v))
        # function returns = pop from stack

    for node_id in graph.nodes:
        if node_id not in discovery:
            dfs(node_id)

    return bridges
```

### Iterative DFS with Explicit Stack (Explicit stack: a user-managed stack data structure)

```python
def dfs_iterative(graph, start_id):
    visited = set()
    stack = [start_id]      # explicit stack

    while stack:
        current = stack.pop()    # pop from top - O(1)

        if current in visited:
            continue
        visited.add(current)

        for neighbor_id, edge in graph.get_neighbors(current):
            if neighbor_id not in visited:
                stack.append(neighbor_id)  # push to top - O(1)

    return visited
```

### Complexity Analysis

| Operation | Time | Space |
|-----------|------|-------|
| Push | O(1) amortized | - |
| Pop | O(1) | - |
| DFS using stack | O(V + E) | O(V) - stack depth |

### Quirks and Edge Cases

1. **Empty stack:** `pop()` on empty list raises `IndexError`
2. **Recursion limit:** Python has default recursion limit of ~1000. Deep graphs can cause `RecursionError`
   ```python
   import sys
   sys.setrecursionlimit(10000)  # increase if needed
   ```
3. **Dynamic array resizing:** Occasional O(n) when array doubles in size

### Stack vs Queue: Order Difference

```
Graph:  A -> B -> D
        |
        v
        C

BFS (Queue):              DFS (Stack):
Visit order: A, B, C, D   Visit order: A, C, B, D (or A, B, D, C)
Level by level            Goes deep first
```

---

## 4. Heap / Priority Queue

### Abstract Data Type (ADT)

**Definition:** A collection that always provides access to the element with highest (or lowest) priority. In a min-heap, the minimum element is always accessible.

**Core Operations:**
| Operation | Description |
|-----------|-------------|
| `insert(item, priority)` | Add item with priority |
| `extract_min()` | Remove and return minimum item |
| `peek_min()` | View minimum without removing |
| `decrease_key(item, new_priority)` | Lower an item's priority |

### Concrete Implementation: Python `heapq`

```python
import heapq

heap = []                      # heap is just a list
heapq.heappush(heap, item)     # insert - O(log n)
min_item = heapq.heappop(heap) # extract min - O(log n)
min_item = heap[0]             # peek min - O(1)
heapq.heapify(existing_list)   # convert list to heap - O(n)
```

**Note:** Python's `heapq` is a MIN-heap. Smallest element is at index 0.

### How Binary Heap Works

**Structure:** Complete binary tree stored in array.

```
Heap as tree:           Heap as array:
       2                [2, 5, 3, 8, 7, 9, 4]
      / \                0  1  2  3  4  5  6
     5   3
    / \ / \
   8  7 9  4

Parent of index i: (i-1) // 2
Left child of i:   2*i + 1
Right child of i:  2*i + 2
```

**Heap Property (Min-Heap):** Every parent <= its children

### Insert Operation (Heappush)

```
Insert 1 into [2, 5, 3, 8, 7, 9, 4]:

Step 1: Add at end
[2, 5, 3, 8, 7, 9, 4, 1]
                    ^

Step 2: Bubble up (swap with parent while smaller)
[2, 5, 3, 1, 7, 9, 4, 8]  <- swap 1 and 8
         ^
[2, 1, 3, 5, 7, 9, 4, 8]  <- swap 1 and 5
   ^
[1, 2, 3, 5, 7, 9, 4, 8]  <- swap 1 and 2
 ^

Time: O(log n) - at most height of tree swaps
```

### Extract Min Operation (Heappop)

```
Extract min from [1, 2, 3, 5, 7, 9, 4, 8]:

Step 1: Save min (1), replace root with last element
[8, 2, 3, 5, 7, 9, 4]
 ^

Step 2: Bubble down (swap with smaller child while larger)
[2, 8, 3, 5, 7, 9, 4]  <- swap 8 with smaller child (2)
   ^
[2, 5, 3, 8, 7, 9, 4]  <- swap 8 with smaller child (5)
      ^

Time: O(log n) - at most height of tree swaps
Return: 1
```

### Used In Project

**File:** `src/algorithms/dijkstra.py`
```python
import heapq

def dijkstra(graph, start_id, target_id):
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0
    previous = {node_id: None for node_id in graph.nodes}
    visited = set()

    # Priority queue: (cost, node_id)
    priority_queue = [(0, start_id)]

    while priority_queue:
        # Extract node with minimum cost - O(log V)
        current_cost, current_node = heapq.heappop(priority_queue)

        if current_node in visited:
            continue
        visited.add(current_node)

        if current_node == target_id:
            return current_cost, reconstruct_path(previous, start_id, target_id)

        for neighbor_id, edge in graph.get_neighbors(current_node):
            if neighbor_id in visited:
                continue

            new_cost = current_cost + edge.energy
            if new_cost < costs[neighbor_id]:
                costs[neighbor_id] = new_cost
                previous[neighbor_id] = current_node
                # Insert with new priority - O(log V)
                heapq.heappush(priority_queue, (new_cost, neighbor_id))

    return float('inf'), []
```

**File:** `features/F6.py` (Prim's MST)
```python
def prim_mst(graph):
    start_node = list(graph.nodes.keys())[0]
    visited = set([start_node])
    mst_edges = []
    total_cost = 0

    # Priority queue: (cost, from_node, to_node)
    edges_pq = []
    for neighbor, edge in graph.get_neighbors(start_node):
        heapq.heappush(edges_pq, (edge.energy, start_node, neighbor))

    while edges_pq:
        cost, u, v = heapq.heappop(edges_pq)  # get cheapest edge

        if v in visited:
            continue

        visited.add(v)
        mst_edges.append((u, v, cost))
        total_cost += cost

        for neighbor, edge in graph.get_neighbors(v):
            if neighbor not in visited:
                heapq.heappush(edges_pq, (edge.energy, v, neighbor))

    return {'mst_edges': mst_edges, 'total_cost': total_cost}
```

### Complexity Analysis

| Operation | Time | Explanation |
|-----------|------|-------------|
| Insert (heappush) | O(log n) | Bubble up through height log n |
| Extract min (heappop) | O(log n) | Bubble down through height log n |
| Peek min | O(1) | Always at index 0 |
| Build heap (heapify) | O(n) | Not O(n log n)! Special bottom-up construction |
| Dijkstra total | O((V+E) log V) | Each vertex extracted once, each edge may cause insert |

### Quirks and Features

1. **Duplicate entries:** `heapq` doesn't support decrease-key, so we add duplicates and skip stale entries:
   ```python
   if current_node in visited:
       continue  # skip - we already processed with lower cost
   ```

2. **Tuple comparison:** When priorities tie, Python compares next tuple element:
   ```python
   heapq.heappush(pq, (5, "apple"))
   heapq.heappush(pq, (5, "banana"))
   # Order: (5, "apple") comes before (5, "banana") because "apple" < "banana"
   ```

3. **Max-heap trick:** Negate values for max-heap:
   ```python
   heapq.heappush(heap, -value)  # insert
   max_val = -heapq.heappop(heap)  # extract max
   ```

### Worst Case Scenario

In Dijkstra on a dense graph (E = V^2), every edge relaxation may add to the heap:
- Up to E insertions = O(E log V)
- V extractions = O(V log V)
- Total: O(E log V) = O(V^2 log V) for dense graphs

---

## 5. Hash Table (Dictionary & Set)

### Abstract Data Type (ADT)

**Dictionary (Map):**
| Operation | Description |
|-----------|-------------|
| `put(key, value)` | Store key-value pair |
| `get(key)` | Retrieve value for key |
| `delete(key)` | Remove key-value pair |
| `contains(key)` | Check if key exists |

**Set:**
| Operation | Description |
|-----------|-------------|
| `add(item)` | Add item to set |
| `remove(item)` | Remove item |
| `contains(item)` | Check membership |

### Concrete Implementation: Python `dict` and `set`

```python
# Dictionary
d = {}
d[key] = value          # put - O(1) average
value = d[key]          # get - O(1) average
del d[key]              # delete - O(1) average
key in d                # contains - O(1) average
d.get(key, default)     # get with default

# Set
s = set()
s.add(item)             # add - O(1) average
s.remove(item)          # remove - O(1) average, raises KeyError if missing
s.discard(item)         # remove - O(1) average, no error if missing
item in s               # contains - O(1) average
```

### How Hash Table Works

```
Hash function maps keys to array indices:

Key: "HUB_CENTRAL"
Hash: hash("HUB_CENTRAL") = 7293847
Index: 7293847 % table_size = 3

Table (array of buckets):
Index:  [0]    [1]    [2]    [3]           [4]    ...
Value:  None   None   None   ("HUB_CENTRAL", hub_data)  None
```

**Collision Handling (Chaining):**
```
When two keys hash to same index:

Index 3: ("HUB_CENTRAL", data1) -> ("DOWNTOWN", data2) -> None
         Linked list of entries at same bucket
```

### Used In Project

**Everywhere!** Hash tables are fundamental to the project.

**File:** `src/Graph/graph.py`
```python
class Graph:
    def __init__(self):
        self.nodes = {}           # dict: node_id -> Node object
        self.adjacency_list = {}  # dict: node_id -> list of (neighbor_id, Edge)

    def has_node(self, node_id):
        return node_id in self.nodes  # O(1) lookup

    def add_node(self, node_id, node_type):
        self.nodes[node_id] = Node(node_id, node_type)  # O(1) insert
        self.adjacency_list[node_id] = []
```

**File:** `src/algorithms/dijkstra.py`
```python
def dijkstra(graph, start_id, target_id):
    # dict for O(1) cost lookups
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0

    # dict for path reconstruction
    previous = {node_id: None for node_id in graph.nodes}

    # set for O(1) visited checks
    visited = set()
```

**File:** `features/F3.py` (Residual graph for max flow)
```python
def build_residual_graph(graph):
    # dict of dicts: residual[from][to] = capacity
    residual = {}

    for node_id in graph.nodes:
        residual[node_id] = {}  # nested dict for each node

    for node_id in graph.nodes:
        for neighbor_id, edge in graph.get_neighbors(node_id):
            residual[node_id][neighbor_id] = edge.capacity  # O(1) assignment
```

### Complexity Analysis

| Operation | Average | Worst Case |
|-----------|---------|------------|
| Insert | O(1) | O(n) |
| Lookup | O(1) | O(n) |
| Delete | O(1) | O(n) |
| Iteration | O(n) | O(n) |

**Why O(n) worst case?** If all keys hash to the same bucket, it becomes a linked list.

### Load Factor and Resizing

```
Load Factor = n / table_size

When load factor exceeds threshold (typically 0.75):
1. Create new table with 2x size
2. Rehash all existing entries
3. Insert into new table

This is why insert is "amortized O(1)" - occasional O(n) resize
```

### Quirks and Features

1. **Key requirements:** Keys must be hashable (immutable):
   ```python
   d = {}
   d["string"] = 1      # OK - strings hashable
   d[(1, 2)] = 2        # OK - tuples hashable
   d[[1, 2]] = 3        # ERROR - lists not hashable
   ```

2. **Dictionary ordering:** Since Python 3.7, `dict` maintains insertion order.

3. **`defaultdict` for cleaner code:**
   ```python
   from collections import defaultdict

   # Instead of:
   if key not in d:
       d[key] = []
   d[key].append(value)

   # Use:
   d = defaultdict(list)
   d[key].append(value)  # auto-creates empty list
   ```

4. **Set operations:**
   ```python
   a = {1, 2, 3}
   b = {2, 3, 4}
   a | b  # union: {1, 2, 3, 4}
   a & b  # intersection: {2, 3}
   a - b  # difference: {1}
   ```

### Worst Case Scenario

**Hash collision attack:** If an attacker knows your hash function, they can craft inputs that all hash to the same bucket, degrading O(1) to O(n).

**In our project:** Not a concern since we control the input (node IDs from JSON files).

---

## 6. Graph (Adjacency List)

### Abstract Data Type (ADT)

**Definition:** A graph G = (V, E) where V is a set of vertices (nodes) and E is a set of edges connecting vertices.

**Core Operations:**
| Operation | Description |
|-----------|-------------|
| `add_vertex(v)` | Add vertex to graph |
| `add_edge(u, v, weight)` | Add edge between u and v |
| `remove_vertex(v)` | Remove vertex and incident edges |
| `remove_edge(u, v)` | Remove edge |
| `get_neighbors(v)` | Get all vertices adjacent to v |
| `has_edge(u, v)` | Check if edge exists |

### Representation Choices

**Adjacency List (Our Choice):**
```python
# dict mapping each node to list of (neighbor, edge_data)
adjacency_list = {
    "HUB": [("A", edge1), ("B", edge2)],
    "A": [("HUB", edge1), ("C", edge3)],
    "B": [("HUB", edge2)],
    "C": [("A", edge3)]
}
```

**Adjacency Matrix (Alternative):**
```python
# 2D array where matrix[i][j] = weight of edge from i to j
#        HUB  A   B   C
matrix = [[0,  5,  3,  0],   # HUB
          [5,  0,  0,  2],   # A
          [3,  0,  0,  0],   # B
          [0,  2,  0,  0]]   # C
```

### Why Adjacency List for This Project?

| Criteria | Adjacency List | Adjacency Matrix |
|----------|----------------|------------------|
| Space | O(V + E) | O(V^2) |
| Add edge | O(1) | O(1) |
| Remove edge | O(degree) | O(1) |
| Check edge exists | O(degree) | O(1) |
| Get neighbors | O(degree) | O(V) |
| Iterate all edges | O(E) | O(V^2) |

**Our drone network is SPARSE:** Not every location connects to every other. With 9 nodes, matrix would have 81 entries but only ~20 edges exist. Adjacency list is much more space-efficient.

### Concrete Implementation

**File:** `src/Graph/graph.py`
```python
class Node:
    def __init__(self, node_id, node_type):
        self.id = node_id
        self.type = node_type  # "distributor", "delivery", "charging"
        self.x = 0
        self.y = 0

class Edge:
    def __init__(self, from_node, to_node, energy=1, capacity=1, bidirectional=False, restricted=False):
        self.from_node = from_node
        self.to_node = to_node
        self.energy = energy        # weight for shortest path
        self.capacity = capacity    # weight for max flow
        self.bidirectional = bidirectional
        self.restricted = restricted  # no-fly zone flag

class Graph:
    def __init__(self):
        self.nodes = {}           # node_id -> Node
        self.adjacency_list = {}  # node_id -> [(neighbor_id, Edge), ...]

    def add_node(self, node_id, node_type):
        self.nodes[node_id] = Node(node_id, node_type)
        self.adjacency_list[node_id] = []

    def add_edge(self, from_id, to_id, energy=1, capacity=1, bidirectional=False, restricted=False):
        edge = Edge(from_id, to_id, energy, capacity, bidirectional, restricted)
        self.adjacency_list[from_id].append((to_id, edge))

        if bidirectional:
            reverse_edge = Edge(to_id, from_id, energy, capacity, bidirectional, restricted)
            self.adjacency_list[to_id].append((from_id, reverse_edge))

    def get_neighbors(self, node_id):
        return self.adjacency_list.get(node_id, [])

    def has_node(self, node_id):
        return node_id in self.nodes
```

### Graph Operations Complexity

| Operation | Time | Explanation |
|-----------|------|-------------|
| Add node | O(1) | Dict insertion |
| Add edge | O(1) | List append |
| Remove node | O(V + E) | Must remove from all adjacency lists |
| Remove edge | O(degree) | Search through neighbor list |
| Get neighbors | O(1) | Dict lookup returns list |
| Has edge | O(degree) | Search through neighbor list |
| Iterate all edges | O(E) | Visit each edge once |

### Directed vs Undirected

**Directed Graph:** Edge (u, v) only goes from u to v.
```
A -> B means you can go from A to B, but not B to A
```

**Undirected Graph:** Edge {u, v} goes both ways.
```
A -- B means you can go from A to B and from B to A
```

**Our project:** We handle this with the `bidirectional` flag. If true, we add two directed edges (one in each direction).

### Weighted Graphs

Each edge has associated weights:
- `energy`: Used by Dijkstra for shortest path (minimize battery usage)
- `capacity`: Used by Max Flow for delivery capacity (max simultaneous drones)

---

## 7. Union-Find (Disjoint Set)

### Abstract Data Type (ADT)

**Definition:** Maintains a collection of disjoint sets supporting efficient union and find operations.

**Core Operations:**
| Operation | Description |
|-----------|-------------|
| `make_set(x)` | Create a set containing only x |
| `find(x)` | Return representative of x's set |
| `union(x, y)` | Merge sets containing x and y |

### Concrete Implementation

```python
class UnionFind:
    def __init__(self, elements):
        self.parent = {x: x for x in elements}  # each element is its own parent initially
        self.rank = {x: 0 for x in elements}    # rank for union by rank optimization

    def find(self, x):
        """Find root with path compression"""
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])  # path compression
        return self.parent[x]

    def union(self, x, y):
        """Union by rank - returns False if already in same set"""
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return False  # already in same set (would create cycle in MST)

        # attach smaller tree under larger tree
        if self.rank[root_x] < self.rank[root_y]:
            self.parent[root_x] = root_y
        elif self.rank[root_x] > self.rank[root_y]:
            self.parent[root_y] = root_x
        else:
            self.parent[root_y] = root_x
            self.rank[root_x] += 1

        return True
```

### How It Works

**Initial state:** Each element in its own set
```
parent: {A: A, B: B, C: C, D: D}
Sets: {A}, {B}, {C}, {D}
```

**After union(A, B):**
```
parent: {A: A, B: A, C: C, D: D}
Sets: {A, B}, {C}, {D}

Tree representation:
  A       C    D
  |
  B
```

**After union(C, D):**
```
parent: {A: A, B: A, C: C, D: C}
Sets: {A, B}, {C, D}

  A       C
  |       |
  B       D
```

**After union(B, D):** (connects the two trees)
```
parent: {A: A, B: A, C: A, D: C}
Sets: {A, B, C, D}

    A
   / \
  B   C
      |
      D
```

### Path Compression

When we `find(D)`, we walk up to root and then flatten:

```
Before find(D):        After find(D):
    A                      A
   / \                   / | \ \
  B   C                 B  C  D (C and D point directly to A)
      |
      D

This makes future finds faster!
```

### Used For (Kruskal's MST)

Union-Find detects whether adding an edge would create a cycle:

```python
def kruskals_mst(graph):
    edges = [(edge.energy, u, v) for u, neighbors in graph.adjacency_list.items()
                                  for v, edge in neighbors]
    edges.sort()  # sort by weight

    uf = UnionFind(graph.nodes.keys())
    mst = []

    for cost, u, v in edges:
        if uf.union(u, v):  # returns True if u and v were in different sets
            mst.append((u, v, cost))
            if len(mst) == len(graph.nodes) - 1:
                break  # MST complete

    return mst
```

**Note:** Our project uses Prim's algorithm (in F6), but Union-Find would be used if we implemented Kruskal's.

### Complexity Analysis

| Operation | Time (without optimizations) | Time (with path compression + union by rank) |
|-----------|------------------------------|---------------------------------------------|
| make_set | O(1) | O(1) |
| find | O(n) | O(alpha(n)) ~ O(1) |
| union | O(n) | O(alpha(n)) ~ O(1) |

Where alpha(n) is the inverse Ackermann function, which is effectively constant (< 5 for any practical input size).

### Quirks

1. **Path compression modifies structure:** `find()` is not a pure read - it modifies parent pointers
2. **Cannot split sets:** Once merged, sets cannot be separated
3. **Works with any hashable elements:** Not just integers

---

## 8. BFS (Breadth-First Search)

### Algorithm Overview

**Type:** Graph traversal
**Strategy:** Visit all neighbors before going deeper (level-by-level)
**Key Property:** Finds shortest path in unweighted graphs

### How It Works

```
Graph:           BFS from A:
    A
   /|\           Level 0: A
  B C D          Level 1: B, C, D
  |   |          Level 2: E, F
  E   F

Queue state at each step:
1. [A]           -> visit A, enqueue B,C,D
2. [B,C,D]       -> visit B, enqueue E
3. [C,D,E]       -> visit C
4. [D,E]         -> visit D, enqueue F
5. [E,F]         -> visit E
6. [F]           -> visit F
7. []            -> done
```

### Implementation

**File:** `src/algorithms/bfs.py`
```python
from collections import deque

def bfs_reachable(graph, start_id, respect_restrictions=True):
    """
    Find all nodes reachable from start using BFS.

    Time Complexity: O(V + E)
    Space Complexity: O(V)
    """
    if not graph.has_node(start_id):
        return set()

    visited = {start_id}          # set for O(1) membership check
    queue = deque([start_id])     # queue for FIFO order

    while queue:
        current = queue.popleft()  # dequeue - O(1)

        for neighbor_id, edge in graph.get_neighbors(current):
            if respect_restrictions and edge.restricted:
                continue

            if neighbor_id not in visited:
                visited.add(neighbor_id)      # O(1)
                queue.append(neighbor_id)     # enqueue - O(1)

    return visited
```

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F1 | `features/F1.py` | Check which delivery points are reachable from hubs |
| F3 | `features/F3.py` | Find augmenting paths in max flow |
| F4 | `features/F4.py` | Count connected components |

### Complexity Analysis

| Aspect | Complexity | Explanation |
|--------|------------|-------------|
| Time | O(V + E) | Each vertex visited once, each edge examined once |
| Space | O(V) | Queue + visited set each hold at most V elements |

### BFS vs DFS Comparison

| Aspect | BFS | DFS |
|--------|-----|-----|
| Data structure | Queue (FIFO) | Stack (LIFO) |
| Order | Level-by-level | Goes deep first |
| Shortest path | Yes (unweighted) | No |
| Memory | More (entire level) | Less (single path) |
| Use case | Shortest path, level-order | Cycle detection, topological sort |

---

## 9. DFS (Depth-First Search)

### Algorithm Overview

**Type:** Graph traversal
**Strategy:** Go as deep as possible before backtracking
**Key Property:** Useful for detecting cycles, topological sort, finding bridges

### How It Works

```
Graph:           DFS from A (recursive):
    A
   /|\           Visit A
  B C D            Visit B (first neighbor of A)
  |   |              Visit E (neighbor of B)
  E   F              Backtrack to B, then A
                   Visit C (second neighbor of A)
                     Backtrack to A
                   Visit D (third neighbor of A)
                     Visit F (neighbor of D)

Order: A, B, E, C, D, F

Stack state (implicit via recursion):
dfs(A) -> dfs(B) -> dfs(E) -> return -> return -> dfs(C) -> return -> dfs(D) -> dfs(F)
```

### Implementation

**Recursive (used in Tarjan's):**
```python
def dfs_recursive(graph, start_id):
    visited = set()

    def dfs(node_id):
        visited.add(node_id)

        for neighbor_id, edge in graph.get_neighbors(node_id):
            if neighbor_id not in visited:
                dfs(neighbor_id)  # recursive call = implicit stack push

    dfs(start_id)
    return visited
```

**Iterative (with explicit stack):**
```python
def dfs_iterative(graph, start_id):
    visited = set()
    stack = [start_id]

    while stack:
        current = stack.pop()  # LIFO - last added is first out

        if current in visited:
            continue
        visited.add(current)

        for neighbor_id, edge in graph.get_neighbors(current):
            if neighbor_id not in visited:
                stack.append(neighbor_id)

    return visited
```

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F4 | `features/F4.py` | Tarjan's bridge-finding algorithm |

### Complexity Analysis

| Aspect | Complexity | Explanation |
|--------|------------|-------------|
| Time | O(V + E) | Each vertex visited once, each edge examined once |
| Space | O(V) | Recursion stack or explicit stack depth |

### Recursion Depth Warning

Python has a default recursion limit (~1000). For deep graphs:
```python
import sys
sys.setrecursionlimit(10000)  # increase limit
```

Or use iterative version to avoid `RecursionError`.

---

## 10. Dijkstra's Algorithm

### Algorithm Overview

**Type:** Single-source shortest path
**Strategy:** Greedy - always process the closest unvisited node
**Key Property:** Guarantees optimal path for non-negative edge weights

### How It Works

```
Graph with weights:
    A --5-- B --2-- D
    |       |
    3       4
    |       |
    C ------6-----

Find shortest path from A to D:

Step 1: Start at A
  distances: A=0, B=inf, C=inf, D=inf
  priority queue: [(0, A)]

Step 2: Process A (cost 0)
  Update B: 0+5=5, Update C: 0+3=3
  distances: A=0, B=5, C=3, D=inf
  priority queue: [(3, C), (5, B)]

Step 3: Process C (cost 3) - smallest in queue
  Update D: 3+6=9
  distances: A=0, B=5, C=3, D=9
  priority queue: [(5, B), (9, D)]

Step 4: Process B (cost 5)
  Update D: 5+2=7 < 9 (better!)
  distances: A=0, B=5, C=3, D=7
  priority queue: [(7, D), (9, D)]  <- duplicate, ok

Step 5: Process D (cost 7) - target reached!
  Shortest path: A -> B -> D with cost 7
```

### Implementation

**File:** `src/algorithms/dijkstra.py`
```python
import heapq

def dijkstra(graph, start_id, target_id, respect_restrictions=True):
    """
    Find minimum-cost path from start to target.

    Time Complexity: O((V + E) log V)
    Space Complexity: O(V)
    """
    if not graph.has_node(start_id) or not graph.has_node(target_id):
        return float('inf'), []

    # Initialize distances to infinity
    costs = {node_id: float('inf') for node_id in graph.nodes}
    costs[start_id] = 0

    # Track path
    previous = {node_id: None for node_id in graph.nodes}

    # Track visited to avoid reprocessing
    visited = set()

    # Priority queue: (cost, node_id)
    priority_queue = [(0, start_id)]

    while priority_queue:
        current_cost, current_node = heapq.heappop(priority_queue)

        # Skip if already visited (stale entry)
        if current_node in visited:
            continue
        visited.add(current_node)

        # Found target
        if current_node == target_id:
            return current_cost, reconstruct_path(previous, start_id, target_id)

        # Relax edges
        for neighbor_id, edge in graph.get_neighbors(current_node):
            if respect_restrictions and edge.restricted:
                continue
            if neighbor_id in visited:
                continue

            new_cost = current_cost + edge.energy

            if new_cost < costs[neighbor_id]:
                costs[neighbor_id] = new_cost
                previous[neighbor_id] = current_node
                heapq.heappush(priority_queue, (new_cost, neighbor_id))

    return float('inf'), []


def reconstruct_path(previous, start_id, target_id):
    """Walk backwards from target to start using parent pointers."""
    path = []
    current = target_id

    while current is not None:
        path.append(current)
        current = previous[current]

    path.reverse()
    return path
```

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F2 | `features/F2.py` | Find minimum-energy flight routes |
| F5 | `features/F5.py` | Calculate distances for facility location |

### Complexity Analysis

| Aspect | Complexity | Explanation |
|--------|------------|-------------|
| Time | O((V + E) log V) | Each vertex extracted once (O(log V)), each edge may cause heap insert (O(log V)) |
| Space | O(V) | Distance array, previous array, priority queue |

### Why It Works (Greedy Correctness)

**Key insight:** When we extract a node from the priority queue, we have found the shortest path to it.

**Proof intuition:**
- We always process the closest unprocessed node
- All edge weights are non-negative
- Any other path to this node would go through unprocessed nodes with higher costs

### Limitations

1. **Negative edges:** Dijkstra fails with negative edge weights (use Bellman-Ford instead)
2. **Dense graphs:** O(V^2 log V) for dense graphs; consider O(V^2) array-based version
3. **No decrease-key:** Python's heapq doesn't support decrease-key, so we add duplicates

---

## 11. Max Flow (Edmonds-Karp)

### Algorithm Overview

**Type:** Network flow
**Strategy:** Repeatedly find augmenting paths using BFS
**Key Property:** BFS ensures polynomial time complexity

### The Max Flow Problem

Given a directed graph with edge capacities, find the maximum flow from source to sink.

```
Example:
        capacity=4
    S ---------> A
    |            |
cap=3         cap=2
    |            |
    v            v
    B ---------> T
        capacity=5

Max flow = 5 (3 through S->B->T, 2 through S->A->T)
```

### How It Works

**Step 1:** Build residual graph (tracks remaining capacity)

**Step 2:** Find augmenting path with BFS

**Step 3:** Find bottleneck (minimum capacity on path)

**Step 4:** Push flow, update residual graph
- Decrease forward capacity
- Increase reverse capacity (allows "undoing")

**Step 5:** Repeat until no path exists

```
Iteration 1:
  Path: S -> A -> T (found by BFS)
  Bottleneck: min(4, 2) = 2
  Push 2 units of flow

  Residual after:
  S --2--> A (was 4)     S <--2-- A (reverse edge created)
  A --0--> T (was 2)     A <--2-- T (reverse edge)

Iteration 2:
  Path: S -> B -> T
  Bottleneck: min(3, 5) = 3
  Push 3 units of flow

Total flow: 2 + 3 = 5
```

### Implementation

**File:** `features/F3.py`
```python
from src.algorithms.bfs import bfs_find_path

def edmonds_karp(graph, source_id, sink_id):
    """
    Find maximum flow using Edmonds-Karp (Ford-Fulkerson with BFS).

    Time Complexity: O(V * E^2)
    Space Complexity: O(V + E)
    """
    if not graph.has_node(source_id) or not graph.has_node(sink_id):
        return 0

    # Build residual graph
    residual = build_residual_graph(graph)
    max_flow = 0

    while True:
        # BFS to find augmenting path
        parent = bfs_find_path(residual, source_id, sink_id)

        if parent is None:
            break  # no more augmenting paths

        # Find bottleneck
        bottleneck = find_bottleneck(residual, parent, source_id, sink_id)

        # Update residual capacities
        update_residual(residual, parent, source_id, sink_id, bottleneck)

        max_flow += bottleneck

    return max_flow


def build_residual_graph(graph):
    """Build initial residual graph from original graph."""
    residual = {node_id: {} for node_id in graph.nodes}

    for node_id in graph.nodes:
        for neighbor_id, edge in graph.get_neighbors(node_id):
            if edge.restricted:
                continue
            residual[node_id][neighbor_id] = edge.capacity
            if neighbor_id not in residual:
                residual[neighbor_id] = {}
            if node_id not in residual[neighbor_id]:
                residual[neighbor_id][node_id] = 0  # reverse edge initially 0

    return residual


def find_bottleneck(residual, parent, source_id, sink_id):
    """Find minimum capacity along augmenting path."""
    bottleneck = float('inf')
    current = sink_id

    while current != source_id:
        prev = parent[current]
        bottleneck = min(bottleneck, residual[prev][current])
        current = prev

    return bottleneck


def update_residual(residual, parent, source_id, sink_id, flow):
    """Update residual graph after pushing flow."""
    current = sink_id

    while current != source_id:
        prev = parent[current]
        residual[prev][current] -= flow  # decrease forward
        residual[current][prev] += flow  # increase reverse
        current = prev
```

### Why Reverse Edges?

Reverse edges allow the algorithm to "undo" flow decisions that turn out to be suboptimal.

```
Example where reverse edges are needed:

Graph:          First path chosen: S->A->B->T
    S
   / \          But optimal is:  S->A->T and S->B->T
  A   B
   \ /          Without reverse edges, we're stuck.
    T           With reverse edges, we can "push back" flow from A->B.
```

### Complexity Analysis

| Aspect | Complexity | Explanation |
|--------|------------|-------------|
| Time | O(V * E^2) | At most O(V * E) augmenting paths, each found in O(E) via BFS |
| Space | O(V + E) | Residual graph storage |

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F3 | `features/F3.py` | Calculate maximum delivery capacity |

---

## 12. Minimum Spanning Tree

### Algorithm Overview

**Problem:** Connect all vertices with minimum total edge weight (no cycles).

**Property:** MST has exactly V-1 edges for V vertices.

### Prim's Algorithm (Used in Project)

**Strategy:** Grow MST from a starting vertex, always adding the cheapest edge that connects to a new vertex.

```
Graph:
    A --4-- B
    |     / |
    1   3   2
    | /     |
    C --5-- D

Prim's from A:

Step 1: Start with A
  MST vertices: {A}
  Available edges: (A,B,4), (A,C,1)
  Choose (A,C,1) - minimum

Step 2: Add C
  MST vertices: {A, C}
  Available edges: (A,B,4), (C,B,3), (C,D,5)
  Choose (C,B,3) - minimum

Step 3: Add B
  MST vertices: {A, C, B}
  Available edges: (A,B,4) skip-already in MST, (B,D,2), (C,D,5)
  Choose (B,D,2) - minimum

Step 4: Add D
  MST vertices: {A, C, B, D} - all vertices included

MST edges: (A,C,1), (C,B,3), (B,D,2)
Total cost: 1 + 3 + 2 = 6
```

### Implementation

**File:** `features/F6.py`
```python
import heapq

def prim_mst(graph):
    """
    Construct MST using Prim's algorithm.

    Time Complexity: O(E log V)
    Space Complexity: O(V + E)
    """
    if graph.node_count() == 0:
        return {'mst_edges': [], 'total_cost': 0, 'connected': True}

    start_node = list(graph.nodes.keys())[0]
    visited = set([start_node])
    mst_edges = []
    total_cost = 0

    # Priority queue: (cost, from_node, to_node)
    edges_pq = []
    for neighbor, edge in graph.get_neighbors(start_node):
        if not edge.restricted:
            heapq.heappush(edges_pq, (edge.energy, start_node, neighbor))

    while edges_pq:
        cost, u, v = heapq.heappop(edges_pq)

        if v in visited:
            continue  # would create cycle

        visited.add(v)
        mst_edges.append((u, v, cost))
        total_cost += cost

        # Add new edges from v
        for neighbor, edge in graph.get_neighbors(v):
            if neighbor not in visited and not edge.restricted:
                heapq.heappush(edges_pq, (edge.energy, v, neighbor))

    is_connected = len(visited) == graph.node_count()

    return {
        'mst_edges': mst_edges,
        'total_cost': total_cost,
        'connected': is_connected
    }
```

### Kruskal's Algorithm (Alternative)

**Strategy:** Sort all edges by weight, add edges that don't create cycles (using Union-Find).

```python
def kruskals_mst(graph):
    # Collect and sort all edges
    edges = []
    for node_id in graph.nodes:
        for neighbor_id, edge in graph.get_neighbors(node_id):
            edges.append((edge.energy, node_id, neighbor_id))
    edges.sort()

    # Initialize Union-Find
    uf = UnionFind(graph.nodes.keys())

    mst_edges = []
    total_cost = 0

    for cost, u, v in edges:
        if uf.union(u, v):  # returns True if no cycle created
            mst_edges.append((u, v, cost))
            total_cost += cost

            if len(mst_edges) == graph.node_count() - 1:
                break

    return mst_edges, total_cost
```

### Prim's vs Kruskal's

| Aspect | Prim's | Kruskal's |
|--------|--------|-----------|
| Data structure | Priority queue | Union-Find + sorted edges |
| Time | O(E log V) | O(E log E) = O(E log V) |
| Better for | Dense graphs | Sparse graphs |
| Approach | Grow from vertex | Process edges globally |

### Complexity Analysis

| Algorithm | Time | Space |
|-----------|------|-------|
| Prim's | O(E log V) | O(V + E) |
| Kruskal's | O(E log E) | O(V + E) |

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F6 | `features/F6.py` | Calculate minimum-cost communication network |

---

## 13. Bridge Detection (Tarjan)

### Algorithm Overview

**Problem:** Find bridges - edges whose removal disconnects the graph.

**Strategy:** DFS with discovery/low time tracking.

### Key Concepts

**Discovery time:** When a node is first visited during DFS.

**Low time:** The lowest discovery time reachable from a node's subtree (including back edges).

**Bridge condition:** Edge (u, v) is a bridge if `low[v] > discovery[u]`
- This means v's subtree has no "escape route" back to u's ancestors
- Removing (u, v) disconnects v's subtree from the rest

### How It Works

```
Graph:          DFS from A:
    A
   / \          discovery: A=0, B=1, C=2, D=3, E=4
  B   C         low:       A=0, B=0, C=2, D=2, E=2
  |   |\
  |   | \       Back edge C-E updates low values
  +---D--E

DFS tree:       Back edge:
    A              D -> E (not shown in tree)
   / \
  B   C
      |
      D
      |
      E

Bridge check:
- (A,B): low[B]=0, discovery[A]=0 -> low[B] <= discovery[A] -> NOT a bridge
- (A,C): low[C]=2, discovery[A]=0 -> low[C] > discovery[A] -> BRIDGE!

The edge (A,C) is a bridge because C's subtree cannot reach back to A.
```

### Implementation

**File:** `features/F4.py`
```python
def find_bridges(graph):
    """
    Find all bridges using Tarjan's algorithm.

    Time Complexity: O(V + E)
    Space Complexity: O(V)
    """
    discovery = {}
    low = {}
    time = [0]  # mutable container for nested function
    bridges = []

    def dfs(u, parent=None):
        discovery[u] = low[u] = time[0]
        time[0] += 1

        for v, edge in graph.get_neighbors(u):
            if v == parent:
                continue  # don't go back to parent
            if edge.restricted:
                continue

            if v in discovery:
                # back edge - update low
                low[u] = min(low[u], discovery[v])
            else:
                # tree edge - recurse
                dfs(v, u)
                low[u] = min(low[u], low[v])

                # check bridge condition
                if low[v] > discovery[u]:
                    bridges.append((u, v))

    # Handle disconnected components
    for node_id in graph.nodes:
        if node_id not in discovery:
            dfs(node_id)

    return bridges
```

### Complexity Analysis

| Aspect | Complexity | Explanation |
|--------|------------|-------------|
| Time | O(V + E) | Single DFS pass |
| Space | O(V) | Discovery/low arrays, recursion stack |

### Used In Project

| Feature | File | Purpose |
|---------|------|---------|
| F4 | `features/F4.py` | Identify critical flight corridors |

---

## 14. Greedy Algorithms

### Algorithm Overview

**Strategy:** Make locally optimal choices at each step, hoping for globally optimal solution.

**Key Property:** Works when problem has "greedy choice property" and "optimal substructure."

### Used In Project: Facility Location (F5)

**Problem:** Place k charging stations to minimize average distance to nearest charger.

**Greedy approach:**
1. For each of k stations to place
2. Try every possible location
3. Choose the one that improves the objective most
4. Repeat

```python
def optimize_charging_placement(graph, k_stations=1):
    """
    Greedy facility location heuristic.

    Time Complexity: O(k * V * (V+E) log V)
    """
    current_chargers = set(graph.get_nodes_by_type('charging'))
    potential_sites = [n for n in graph.nodes if n not in current_chargers]

    initial_score = calculate_network_score(graph, list(current_chargers))
    newly_added = []

    for _ in range(k_stations):
        best_candidate = None
        best_score = float('inf')

        # Try every potential site
        for candidate in potential_sites:
            trial_chargers = list(current_chargers) + newly_added + [candidate]
            score = calculate_network_score(graph, trial_chargers)

            if score < best_score:
                best_score = score
                best_candidate = candidate

        if best_candidate:
            newly_added.append(best_candidate)
            potential_sites.remove(best_candidate)

    return newly_added
```

### Why Greedy Works Here

1. **Approximation is acceptable:** Optimal facility location is NP-hard, but greedy gives good results
2. **Independent choices:** Each station placement doesn't invalidate previous choices
3. **Monotonic improvement:** Adding a station can only improve (or maintain) the score

### Greedy Algorithms in Project

| Feature | Algorithm | Greedy Choice |
|---------|-----------|---------------|
| F5 | Facility Location | Place station that minimizes average distance |
| F6 | Prim's MST | Add cheapest edge to new vertex |
| F2 | Dijkstra | Process closest unvisited node |

---

## 15. Complexity Summary Tables

### Data Structure Operations

| Data Structure | Insert | Delete | Search | Access |
|----------------|--------|--------|--------|--------|
| Python `list` | O(1) amortized (end) | O(n) (middle) | O(n) | O(1) |
| Python `deque` | O(1) (both ends) | O(1) (both ends) | O(n) | O(n) |
| Python `dict` | O(1) avg | O(1) avg | O(1) avg | O(1) avg |
| Python `set` | O(1) avg | O(1) avg | O(1) avg | N/A |
| Binary Heap | O(log n) | O(log n) | O(n) | O(1) (min) |
| Union-Find | N/A | N/A | O(alpha(n)) | N/A |

### Algorithm Complexities

| Algorithm | Time | Space | Used In |
|-----------|------|-------|---------|
| BFS | O(V + E) | O(V) | F1, F3, F4 |
| DFS | O(V + E) | O(V) | F4 |
| Dijkstra | O((V+E) log V) | O(V) | F2, F5 |
| Edmonds-Karp | O(V * E^2) | O(V + E) | F3 |
| Prim's MST | O(E log V) | O(V + E) | F6 |
| Tarjan's Bridges | O(V + E) | O(V) | F4 |
| Greedy FLP | O(k * V * (V+E) log V) | O(V) | F5 |

### Feature Summary

| Feature | Problem Type | Algorithm | Key Data Structures |
|---------|--------------|-----------|---------------------|
| F1 | Graph Traversal | BFS | Queue, Set |
| F2 | Shortest Path | Dijkstra | Priority Queue, Dict |
| F3 | Max Flow | Edmonds-Karp | Queue, Dict of Dicts |
| F4 | Bridge Detection | Tarjan's DFS | Stack (implicit), Dict |
| F5 | Facility Location | Greedy + Dijkstra | Priority Queue, Set |
| F6 | MST | Prim's | Priority Queue, Set |

---

## 16. Alternative Approaches (Why We Rejected Them)

This section is crucial for oral exams. The professor may ask "Why didn't you use X instead?"

### Graph Representation

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Adjacency List | Adjacency Matrix | Matrix wastes O(V^2) space on sparse graphs. Our drone network is sparse - not every location connects to every other. |

### F1: Reachability (BFS)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| BFS | DFS | Both work for reachability with same O(V+E) complexity. BFS preferred because it finds nodes in order of distance from source (level-by-level). |
| BFS | Floyd-Warshall | O(V^3) is excessive when we only need single-source reachability. Floyd-Warshall computes all-pairs which we don't need. |

### F2: Shortest Path (Dijkstra)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Dijkstra | Bellman-Ford | Our edge weights (energy) are always positive. Bellman-Ford handles negative weights but is O(V*E), slower than Dijkstra's O((V+E) log V). |
| Dijkstra | A* Search | A* could be faster with good heuristic (Euclidean distance). Rejected for simplicity - Dijkstra sufficient for our network sizes. A* requires careful heuristic design. |
| Dijkstra | Floyd-Warshall | O(V^3) is excessive when we only need single-source queries, not all-pairs. |

### F3: Max Flow (Edmonds-Karp)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Edmonds-Karp | Dinic's | Dinic's is faster O(V^2*E) but more complex to implement. Edmonds-Karp is sufficient for our network sizes. |
| Edmonds-Karp | Push-Relabel | Often faster in practice but more complex and harder to debug/verify correctness. |
| Edmonds-Karp (BFS) | Ford-Fulkerson (DFS) | DFS version is simpler but not polynomial for arbitrary capacities. BFS guarantees polynomial time O(V*E^2). |

### F4: Bridge Detection (Tarjan's)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Tarjan's DFS | Brute Force | Removing each edge and checking connectivity is O(E*(V+E)), far too slow. Tarjan's achieves O(V+E). |
| Tarjan's | Chain Decomposition | Also linear time but Tarjan's is more widely known and documented. |

### F5: Charging Optimization (Greedy)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Greedy Heuristic | k-Means Clustering | k-Means uses Euclidean distance, doesn't respect graph topology. May suggest locations that are unreachable via edges. |
| Greedy Heuristic | Integer Linear Programming | ILP gives exact optimal solution but k-Median is NP-Hard. Infeasible for larger networks. |
| Greedy | Local Search | Could enhance greedy solution but adds complexity. Greedy provides good enough approximation. |

### F6: MST (Prim's)

| We Used | Alternative | Why Rejected |
|---------|-------------|--------------|
| Prim's | Kruskal's | Both achieve O(E log V). Prim's is more natural for adjacency list representation. Kruskal's requires Union-Find data structure. |
| Prim's | Boruvka's | Boruvka's good for parallel implementation. No parallelization needed; Prim's is simpler for sequential code. |

### Quick Reference: When to Use What

| Problem Type | Best Algorithm | When to Use Alternative |
|--------------|----------------|------------------------|
| Unweighted shortest path | BFS | - |
| Weighted shortest path (positive) | Dijkstra | Bellman-Ford if negative weights |
| Weighted shortest path (negative) | Bellman-Ford | Dijkstra if all positive (faster) |
| All-pairs shortest path | Floyd-Warshall | Multiple Dijkstra if sparse graph |
| Reachability | BFS or DFS | Either works equally |
| Max Flow | Edmonds-Karp | Dinic's for very large graphs |
| MST (dense graph) | Prim's | - |
| MST (sparse graph) | Kruskal's | - |
| MST (parallel) | Boruvka's | - |

---

## Quick Exam Tips

### If Asked "Where Would You Like to Start?"

**Good topics to pick based on our project:**

1. **Heaps/Priority Queues** - Used in Dijkstra (F2), Prim's (F6)
   - Know: insert, extract-min, bubble up/down, why O(log n)

2. **Hash Tables** - Used everywhere (dict, set)
   - Know: hashing, collisions, O(1) average vs O(n) worst case

3. **Graphs** - Core of the entire project
   - Know: adjacency list vs matrix, directed vs undirected, weighted

4. **Queues** - Used in BFS (F1, F3)
   - Know: FIFO, why deque over list, BFS level-order traversal

5. **Stacks** - Used in DFS (F4)
   - Know: LIFO, recursion as implicit stack, DFS traversal

### Key Formulas to Remember

- **BFS/DFS:** O(V + E) time, O(V) space
- **Dijkstra:** O((V+E) log V) time with binary heap
- **MST:** V-1 edges for V vertices
- **Max Flow:** Flow in = Flow out (conservation)

### Common Follow-up Questions

1. "Why did you choose this data structure?"
2. "What's the worst case?"
3. "How does this relate to your project?"
4. "What happens when you delete/insert?"
5. "Could you use a different algorithm? What are the trade-offs?"

---

**End of Quick Reference Guide**
