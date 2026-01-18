"""
Simple Network Visualization Module

Displays static network graph view.

Requirements (optional):
    pip install matplotlib networkx
"""

# check for optional dependencies
try:
    import matplotlib.pyplot as plt
    import networkx as nx
    HAS_VISUALIZATION = True
except ImportError:
    HAS_VISUALIZATION = False
    plt = None
    nx = None


def check_dependencies():
    """Check if visualization dependencies are available."""
    if not HAS_VISUALIZATION:
        print("\n" + "=" * 50)
        print("  VISUALIZATION NOT AVAILABLE")
        print("=" * 50)
        print("\n  Install with:")
        print("    pip install matplotlib networkx")
        print("=" * 50 + "\n")
        return False
    return True


# color scheme
COLORS = {
    'distributor': '#FF6B6B',   # red - hubs
    'delivery': '#4ECDC4',       # teal - delivery points
    'charging': '#FFE66D',       # yellow - charging stations
    'relay': '#95E1D3',          # light green - relay stations
    'default': '#C0C0C0',        # gray - unknown type
    'edge_normal': '#CCCCCC',    # light gray - normal edges
    'edge_restricted': '#FF0000', # red - no-fly zones
}


def get_node_color(node_type):
    """Get color based on node type."""
    return COLORS.get(node_type, COLORS['default'])


def build_networkx_graph(graph):
    """Convert our Graph to networkx format."""
    if not check_dependencies():
        return None

    G = nx.DiGraph()

    # add nodes with positions and types
    for node_id, node in graph.nodes.items():
        G.add_node(node_id,
                   pos=(node.x, node.y),
                   node_type=node.type)

    # add edges
    for node_id in graph.adjacency_list:
        for neighbor_id, edge in graph.adjacency_list[node_id]:
            G.add_edge(node_id, neighbor_id,
                      energy=edge.energy,
                      capacity=edge.capacity,
                      restricted=edge.restricted)

    return G


def draw_network(graph, title="Drone Network"):
    """
    Draw the network graph.

    Args:
        graph: Graph object
        title: Window title
    """
    if not check_dependencies():
        return

    G = build_networkx_graph(graph)
    if G is None:
        return

    fig, ax = plt.subplots(1, 1, figsize=(12, 8))

    # get positions from node attributes
    pos = nx.get_node_attributes(G, 'pos')

    # if no positions, use spring layout
    if not pos or all(p == (0, 0) for p in pos.values()):
        pos = nx.spring_layout(G, k=2, iterations=50)

    # draw edges
    edge_colors = []
    for u, v, data in G.edges(data=True):
        if data.get('restricted', False):
            edge_colors.append(COLORS['edge_restricted'])
        else:
            edge_colors.append(COLORS['edge_normal'])

    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=edge_colors,
                           alpha=0.6, arrows=True, arrowsize=15,
                           connectionstyle="arc3,rad=0.1")

    # draw nodes
    node_colors = []
    for node in G.nodes():
        node_type = G.nodes[node].get('node_type', 'default')
        node_colors.append(get_node_color(node_type))

    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors,
                           node_size=500, alpha=0.9)

    # draw labels
    nx.draw_networkx_labels(G, pos, ax=ax, font_size=8, font_weight='bold')

    # draw edge labels (energy cost)
    edge_labels = {(u, v): d['energy'] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=ax, font_size=7)

    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.axis('off')

    # legend
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=COLORS['distributor'],
                   markersize=10, label='Hub'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=COLORS['delivery'],
                   markersize=10, label='Delivery'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=COLORS['charging'],
                   markersize=10, label='Charging'),
        plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=COLORS['relay'],
                   markersize=10, label='Relay'),
    ]
    ax.legend(handles=legend_elements, loc='upper left')

    plt.tight_layout()
    plt.show()
