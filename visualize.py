#!/usr/bin/env python
"""
Simple Network Visualizer
Run: python visualize.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.Graph.loader import load_graph_from_json_file
from src.visualization import check_dependencies, draw_network, HAS_VISUALIZATION


def get_json_files():
    """Get all JSON files from data folder."""
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    files = []
    for f in sorted(os.listdir(data_dir)):
        if f.endswith('.json'):
            files.append(os.path.join(data_dir, f))
    return files


def main():
    if not HAS_VISUALIZATION:
        check_dependencies()
        return

    files = get_json_files()
    if not files:
        print("No JSON files found in data/")
        return

    print("\n=== Network Visualizer ===\n")
    print("Select a network file:\n")
    for i, f in enumerate(files, 1):
        print(f"  {i}. {os.path.basename(f)}")

    print()
    choice = input("Enter number: ").strip()

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(files):
            filepath = files[idx]
            print(f"\nLoading: {os.path.basename(filepath)}")
            graph = load_graph_from_json_file(filepath)
            print(f"Nodes: {graph.node_count()}, Edges: {graph.edge_count()}\n")
            draw_network(graph, title=os.path.basename(filepath))
        else:
            print("Invalid selection")
    except ValueError:
        print("Please enter a number")


if __name__ == "__main__":
    main()
