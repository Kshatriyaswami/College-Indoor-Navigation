
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def audit_system():
    with open(NODES_PATH, 'r') as f:
        nodes = json.load(f)['nodes']
    with open(EDGES_PATH, 'r') as f:
        edges = json.load(f)['edges']

    node_ids = {n['id'] for n in nodes}
    edge_nodes = set()
    for e in edges:
        edge_nodes.add(e['from'])
        edge_nodes.add(e['to'])

    # 1. Find Disconnected Nodes (Islands)
    islands = node_ids - edge_nodes
    print(f"--- Founds {len(islands)} Disconnected Nodes ---")
    for i in islands:
        # Get node details
        n = next((x for x in nodes if x['id'] == i), None)
        print(f"Island: {i} ({n.get('name', 'Unknown')}) - Floor: {n.get('floor', 'Unknown')}")

    # 2. Check for missing SVG IDs in Nodes (if we could check SVGs, but logic-wise)
    # 3. Check for Inter-floor connections
    lifts = [n['id'] for n in nodes if n['type'] == 'lift']
    stairs = [n['id'] for n in nodes if n['type'] == 'stair']  # Assuming type stair exists?
    
    print("\n--- Checking Vertical Connections ---")
    for lift in lifts:
        connected = False
        for e in edges:
            if (e['from'] == lift and e['to'] in lifts) or (e['to'] == lift and e['from'] in lifts):
                connected = True
        if not connected:
            print(f"Lift Node potentially disconnected vertically: {lift}")

if __name__ == "__main__":
    audit_system()
