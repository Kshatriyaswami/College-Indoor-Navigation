import json
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def repair_edges():
    print("Repairing Backdrop Edges...")
    
    with open(EDGES_PATH, 'r') as f:
        data = json.load(f)
        edges = data['edges']

    # Define Critical Backbone Connections (Node A <-> Node B)
    # These link Structural Nodes (Entrances, Stairs, Lifts) to the Corridors
    # The 'weight' is approximate distance
    backbone_patches = [
        # Ground Floor Connectivity
        {"from": "node-g-ent-main", "to": "node-g-cor-main", "weight": 2},
        {"from": "node-g-lift", "to": "node-g-cor-main", "weight": 2},
        # "node-g-cor-main" connects to "node-g-cor-side" usually
        {"from": "node-g-cor-main", "to": "node-g-cor-side", "weight": 5},

        # First Floor
        {"from": "node-f1-lift", "to": "node-f1-cor-main", "weight": 2},
        {"from": "node-f1-cor-main", "to": "node-f1-cor-side", "weight": 5},

        # Second Floor
        {"from": "node-f2-lift", "to": "node-f2-cor-main", "weight": 2},
        {"from": "node-f2-cor-main", "to": "node-f2-cor-side", "weight": 5},

        # Third Floor
        {"from": "node-f3-lift", "to": "node-f3-cor-main", "weight": 2},
        
        # Basement
        {"from": "node-b-ent-main", "to": "node-b-cor-main", "weight": 2},
        {"from": "node-b-lift", "to": "node-b-cor-main", "weight": 2},

        # Vertical Connections (Stairs/Lifts logic usually handled by name, but we can explicit link if needed)
        # Assuming lifts are same shaft: node-g-lift <-> node-f1-lift etc?
        # Usually we link 'node-g-lift' to 'node-f1-lift' with high weight?
        # Or does the pathfinder handle floor jumps? 
        # The pathfinder "get_floor_level" logic implies it handles instructions, but the graph must be connected.
        # Let's add vertical lift backbone
        {"from": "node-b-lift", "to": "node-g-lift", "weight": 10},
        {"from": "node-g-lift", "to": "node-f1-lift", "weight": 10},
        {"from": "node-f1-lift", "to": "node-f2-lift", "weight": 10},
        {"from": "node-f2-lift", "to": "node-f3-lift", "weight": 10},
        
        # Connect key rooms to corridors (Quick Patch for common/prominent rooms)
        {"from": "office-011", "to": "node-g-cor-main", "weight": 3}, # Principal
        {"from": "office-015", "to": "node-g-cor-main", "weight": 4}, # Conference
        {"from": "room-library", "to": "node-g-cor-side", "weight": 4},
        
        {"from": "office-132", "to": "node-f1-cor-main", "weight": 3}, # Comp HOD
        {"from": "office-133", "to": "node-f1-cor-side", "weight": 3}, # ENTC HOD
    ]
    
    # Add if not exists
    existing_keys = set()
    for e in edges:
        # Undirected check
        key1 = f"{e['from']}|{e['to']}"
        key2 = f"{e['to']}|{e['from']}"
        existing_keys.add(key1)
        existing_keys.add(key2)
        
    count = 0
    for patch in backbone_patches:
        key = f"{patch['from']}|{patch['to']}"
        if key not in existing_keys:
            edges.append(patch)
            existing_keys.add(key)
            existing_keys.add(f"{patch['to']}|{patch['from']}")
            count += 1
            
    with open(EDGES_PATH, 'w') as f:
        json.dump({"edges": edges}, f, indent=2)
        
    print(f"Patched {count} backbone edges.")

if __name__ == "__main__":
    repair_edges()
