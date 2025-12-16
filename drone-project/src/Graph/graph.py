"""
core graph data structure for drone delivery network

contains the fundamental classes for representing the drone network:
- Node: Represents locations (hubs, charging stations, delivery points)
- Edge: Represents flight corridors with properties (energy, capacity, restrictions)
- Graph: The main data structure that holds and manages the network
"""

class Node:
    """
    Represents a location in the drone network.

    Types:
    - 'distributor': Distribution hub where drones start
    - 'delivery': Delivery destination
    - 'charging': Charging station for drones to recharge
    """

    def __init__(self, node_id, node_type):
        """
        Initialize a network node.

        Args:
            node_id (str): Unique identifier for this node
            node_type (str): Type of node ('distributor', 'delivery', 'charging')
        """
        self.id = node_id
        self.type = node_type

    def __repr__(self):
        """String representation for debugging"""
        return f"Node({self.id}, {self.type})"

    def __eq__(self, other):
        """Check equality based on node ID"""
        if isinstance(other, Node):
            return self.id == other.id
        return False

    def __hash__(self):
        """Make Node hashable so it can be used in sets/dicts"""
        return hash(self.id)


class Edge:
    """
    Represents a flight corridor between two nodes.

    Properties:
    - energy: Energy consumption for drone to fly this corridor
    - capacity: Maximum number of drones that can use this corridor simultaneously
    - bidirectional: Whether drones can fly both directions
    - restricted: Whether this corridor is currently a no-fly zone
    """

    def __init__(self, from_node, to_node, energy=1, capacity=1, bidirectional=False, restricted=False):
        """
        Initialize a flight corridor.

        Args:
            from_node (str): Starting node ID
            to_node (str): Ending node ID
            energy (int/float): Energy cost to traverse this corridor
            capacity (int): Maximum concurrent drones
            bidirectional (bool): Can fly both directions?
            restricted (bool): Is this a no-fly zone?
        """
        self.from_node = from_node
        self.to_node = to_node
        self.energy = energy
        self.capacity = capacity
        self.bidirectional = bidirectional
        self.restricted = restricted

    def __repr__(self):
        """String representation for debugging"""
        direction = "<->" if self.bidirectional else "->"
        status = " [NO-FLY]" if self.restricted else ""
        return f"Edge({self.from_node} {direction} {self.to_node}, energy={self.energy}, cap={self.capacity}{status})"


class Graph:
    """
    Main graph data structure for the drone delivery network.

    Uses adjacency list representation:
    - self.nodes: Dictionary mapping node_id -> Node object
    - self.adjacency_list: Dictionary mapping node_id -> list of (neighbor_id, Edge) tuples

    Why adjacency list?
    - Efficient for sparse graphs (most nodes aren't connected to all others)
    - O(1) to check if a node exists
    - O(degree) to get all neighbors of a node
    - Space: O(V + E) where V = nodes, E = edges
    """

    def __init__(self):
        """Initialize an empty graph"""
        self.nodes = {}  # {node_id: Node object}
        self.adjacency_list = {}  # {node_id: [(neighbor_id, Edge object), ...]}

    def add_node(self, node_id, node_type):
        """
        Add a node to the graph.

        Args:
            node_id (str): Unique identifier
            node_type (str): 'distributor', 'delivery', or 'charging'

        Returns:
            bool: True if added, False if node already exists
        """
        if node_id in self.nodes:
            print(f"Warning: Node {node_id} already exists")
            return False

        self.nodes[node_id] = Node(node_id, node_type)
        self.adjacency_list[node_id] = []  # initialize empty neighbor list
        return True

    def remove_node(self, node_id):
        """
        Remove a node and all its connected edges.

        Args:
            node_id (str): Node to remove

        Returns:
            bool: True if removed, False if node doesn't exist
        """
        if node_id not in self.nodes:
            print(f"Warning: Node {node_id} does not exist")
            return False

        # Remove the node
        del self.nodes[node_id]
        del self.adjacency_list[node_id]

        # Remove all edges TO this node from other nodes
        for neighbors in self.adjacency_list.values():
            # Filter out edges that go to the removed node
            neighbors[:] = [(neighbor, edge) for neighbor, edge in neighbors
                           if neighbor != node_id]

        return True

    def add_edge(self, from_node, to_node, energy=1, capacity=1, bidirectional=False, restricted=False):
        """
        Add a flight corridor between two nodes.

        Args:
            from_node (str): Starting node
            to_node (str): Ending node
            energy (int/float): Energy cost
            capacity (int): Max concurrent drones
            bidirectional (bool): Two-way corridor?
            restricted (bool): No-fly zone?

        Returns:
            bool: True if added, False if either node doesn't exist
        """
        # Validate both nodes exist
        if from_node not in self.nodes:
            print(f"Error: Node {from_node} does not exist")
            return False
        if to_node not in self.nodes:
            print(f"Error: Node {to_node} does not exist")
            return False

        # create the edge
        edge = Edge(from_node, to_node, energy, capacity, bidirectional, restricted)

        # add forward direction
        self.adjacency_list[from_node].append((to_node, edge))

        # if bidirectional, add reverse direction
        if bidirectional:
            reverse_edge = Edge(to_node, from_node, energy, capacity, bidirectional, restricted)
            self.adjacency_list[to_node].append((from_node, reverse_edge))

        return True

    def remove_edge(self, from_node, to_node):
        """
        Remove a flight corridor.

        Args:
            from_node (str): Starting node
            to_node (str): Ending node

        Returns:
            bool: True if removed, False if edge doesn't exist
        """
        if from_node not in self.adjacency_list:
            return False

        # Find and remove the edge
        original_length = len(self.adjacency_list[from_node])
        self.adjacency_list[from_node] = [
            (neighbor, edge) for neighbor, edge in self.adjacency_list[from_node]
            if neighbor != to_node
        ]

        return len(self.adjacency_list[from_node]) < original_length

    def get_neighbors(self, node_id):
        """
        Get all neighbors of a node (nodes it can directly fly to).

        Args:
            node_id (str): Node to get neighbors for

        Returns:
            list: List of (neighbor_id, Edge) tuples, or empty list if node doesn't exist
        """
        return self.adjacency_list.get(node_id, [])

    def get_edge(self, from_node, to_node):
        """
        Get the edge between two nodes.

        Args:
            from_node (str): Starting node
            to_node (str): Ending node

        Returns:
            Edge: Edge object if exists, None otherwise
        """
        if from_node not in self.adjacency_list:
            return None

        for neighbor, edge in self.adjacency_list[from_node]:
            if neighbor == to_node:
                return edge

        return None

    def get_nodes_by_type(self, node_type):
        """
        Get all nodes of a specific type.

        Args:
            node_type (str): 'distributor', 'delivery', or 'charging'

        Returns:
            list: List of node IDs matching the type
        """
        return [node_id for node_id, node in self.nodes.items()
                if node.type == node_type]

    def has_node(self, node_id):
        """Check if a node exists in the graph"""
        return node_id in self.nodes

    def has_edge(self, from_node, to_node):
        """Check if an edge exists between two nodes"""
        return self.get_edge(from_node, to_node) is not None

    def get_all_edges(self):
        """
        Get all edges in the graph.

        Returns:
            list: List of Edge objects
        """
        edges = []
        seen = set()  # To avoid duplicating bidirectional edges

        for node_id, neighbors in self.adjacency_list.items():
            for neighbor_id, edge in neighbors:
                # For bidirectional edges, only add once
                edge_key = tuple(sorted([node_id, neighbor_id]))
                if edge.bidirectional and edge_key in seen:
                    continue
                seen.add(edge_key)
                edges.append(edge)

        return edges

    def node_count(self):
        """Get total number of nodes"""
        return len(self.nodes)

    def edge_count(self):
        """Get total number of edges (counting bidirectional as 2)"""
        total = 0
        for neighbors in self.adjacency_list.values():
            total += len(neighbors)
        return total

    def __str__(self):
        """Human-readable string representation of the graph"""
        result = f"Graph: {self.node_count()} nodes, {self.edge_count()} edges\n"
        result += "\nNodes:\n"
        for node_id, node in self.nodes.items():
            result += f"  {node}\n"
        result += "\nEdges:\n"
        for node_id, neighbors in self.adjacency_list.items():
            for neighbor_id, edge in neighbors:
                result += f"  {edge}\n"
        return result


# example usage and testing
if __name__ == "__main__":
    print("=== Testing Graph Data Structure ===\n")

    # create a new graph
    g = Graph()

    # add nodes
    print("Adding nodes...")
    g.add_node("HUB1", "distributor")
    g.add_node("A1", "delivery")
    g.add_node("A2", "delivery")
    g.add_node("CHARGE1", "charging")

    # add edges
    print("Adding edges...")
    g.add_edge("HUB1", "A1", energy=10, capacity=3, bidirectional=True)
    g.add_edge("HUB1", "CHARGE1", energy=5, capacity=5, bidirectional=True)
    g.add_edge("CHARGE1", "A2", energy=8, capacity=2, bidirectional=False)

    # print the graph
    print("\n" + str(g))

    # test getting neighbors
    print("Neighbors of HUB1:")
    for neighbor, edge in g.get_neighbors("HUB1"):
        print(f"  Can fly to {neighbor} (energy={edge.energy})")

    # test getting nodes by type
    print("\nAll delivery points:")
    for delivery in g.get_nodes_by_type("delivery"):
        print(f"  {delivery}")

    # test edge retrieval
    print("\nEdge from HUB1 to A1:")
    edge = g.get_edge("HUB1", "A1")
    print(f"  {edge}")

    print("\n=== Tests Complete ===")