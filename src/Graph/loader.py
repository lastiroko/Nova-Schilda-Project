# src/graph/loader.py
"""
Load a JSON network file into graph.py
"""

import json
from .graph import Graph

def load_graph_from_json_file(filepath):
    """
    Parse JSON file and build Graph object.

    JSON format:
    {
      "nodes": [{"id":"HUB","type":"distributor", ...}, ...],
      "edges": [{"from":"HUB","to":"A1","energy":10,"capacity":2,"bidirectional":true,"restricted":false}, ...]
    }
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    graph = Graph()

    # add nodes
    for node in data.get("nodes", []):
        node_id = node["id"]
        node_type = node.get("type", "delivery")
        graph.add_node(node_id, node_type)

    # add edges
    for edge in data.get("edges", []):
        from_node = edge["from"]
        to_node = edge["to"]
        energy = edge.get("energy", 1)
        capacity = edge.get("capacity", 1)
        bidirectional = edge.get("bidirectional", False)
        restricted = edge.get("restricted", False)

        # add forward edge
        added = graph.add_edge(from_node, to_node, energy=energy,
                               capacity=capacity, bidirectional=False, restricted=restricted)
        if not added:
            # if failed, warn (graph.add_edge already prints)
            pass

        # if the JSON says bidirectional: also add reverse with possibly different attributes
        if bidirectional:
            # if energy differs by direction you should include separate entries in JSON
            # but if the JSON marks the single edge bidirectional, we copy the same energy & capacity back
            graph.add_edge(to_node, from_node, energy=energy,
                           capacity=capacity, bidirectional=False, restricted=restricted)

    return graph
