
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def update_edges():
    with open(EDGES_PATH, 'r') as f:
        data = json.load(f)
    
    edges = data.get('edges', [])
    
    # helper to check if edge exists
    def edge_exists(u, v):
        return any((e['from'] == u and e['to'] == v) or (e['from'] == v and e['to'] == u) for e in edges)

    # helper to add edge
    def add_edge(u, v, weight=1.0):
        if not edge_exists(u, v):
            edges.append({"from": u, "to": v, "weight": weight})
            print(f"Added edge: {u} <-> {v}")

    # Remove old lab-206 edges
    edges = [e for e in edges if e['from'] != "lab-206" and e['to'] != "lab-206"]
    
    # New Connections
    
    # Second Floor (Computer Dept)
    # Connecting to node-f2-cor-main (Central) or node-f2-cor-side (Left?)
    # Existing 206 was connected to node-f2-cor-main.
    add_edge("office-206a", "node-f2-cor-main")
    add_edge("office-206b", "node-f2-cor-main")
    add_edge("room-200", "node-f2-cor-main")
    add_edge("room-200b", "node-f2-cor-main")
    add_edge("office-209", "node-f2-cor-main")
    add_edge("office-210", "node-f2-cor-main")
    
    # Basement (Civil/Mech)
    add_edge("lab-b3", "node-b-cor-main")
    add_edge("room-b4", "node-b-cor-main") # Ensure store is connected if not already
    
    # First Floor (ENTC/Civil)
    # 102, 105 -> 101 is on node-f1-cor-side. 103, 104, 106, 107 are on side.
    add_edge("room-102", "node-f1-cor-side")
    add_edge("room-105", "node-f1-cor-side")
    add_edge("lab-108", "node-f1-cor-side")
    
    # Ground Floor (Civil)
    # 005, 008 -> 006, 007 are on node-g-cor-side (or left).
    # 001 is on side.
    add_edge("room-005", "node-g-cor-side")
    add_edge("room-008", "node-g-cor-side")
    
    # Ensure existing newly added Civil labs are also connected if missed
    add_edge("lab-b5", "node-b-cor-main")
    
    # Save
    data['edges'] = edges
    with open(EDGES_PATH, 'w') as f:
        json.dump(data, f, indent=2)
    print("Edges updated successfully.")

if __name__ == "__main__":
    update_edges()
