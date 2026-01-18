"""
Load a JSON network file into graph.py

Supports both formats:
- Project format: type="distributor", energy=X
- Professor's test data: type="hub", energy_cost=X
"""

import json
from .graph import Graph


# map professor's node types to our internal types
NODE_TYPE_MAP = {
    "hub": "distributor",       # professor uses "hub", we use "distributor"
    "distributor": "distributor",
    "delivery": "delivery",
    "charging": "charging",
    "relay": "relay",           # new type from professor's data
}


def load_graph_from_json_file(filepath):
    """
    Parse JSON file and build Graph object.

    Supports two JSON formats:

    Project format:
    {
      "nodes": [{"id":"HUB","type":"distributor", ...}, ...],
      "edges": [{"from":"HUB","to":"A1","energy":10,"capacity":2,"bidirectional":true,"restricted":false}, ...]
    }

    Professor's format:
    {
      "nodes": [{"id":"HUB","type":"hub","name":"Central Hub", ...}, ...],
      "edges": [{"from":"HUB","to":"D1","energy_cost":10,"capacity":2,"distance":5,"bidirectional":false,"restricted":false}, ...]
    }
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    graph = Graph()

    # add nodes
    for node in data.get("nodes", []):
        node_id = node["id"]
        raw_type = node.get("type", "delivery")
        # map to internal type (handles "hub" -> "distributor")
        node_type = NODE_TYPE_MAP.get(raw_type, raw_type)
        # get coordinates for visualization
        x = node.get("x", 0)
        y = node.get("y", 0)
        graph.add_node(node_id, node_type, x, y)

    # add edges
    for edge in data.get("edges", []):
        from_node = edge["from"]
        to_node = edge["to"]
        # support both "energy" (our format) and "energy_cost" (professor's format)
        energy = edge.get("energy") or edge.get("energy_cost", 1)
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
