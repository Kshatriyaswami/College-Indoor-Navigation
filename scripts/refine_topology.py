import json
import os
import csv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")
CSV_PATH = os.path.join(BASE_DIR, "src", "data", "SNJB_Master_Room_List_FINAL.csv")

def refine_topology():
    # 1. Load Nodes
    with open(NODES_PATH, 'r') as f:
        nodes_data = json.load(f)
    nodes = nodes_data.get('nodes', [])
    
    # 2. Check/Add Backbone Nodes (Ground & First)
    # Ground: Left, Center (Main), Right
    # First: Left, Center (Main), Right
    
    backbone_defs = [
        {"id": "node-g-cor-left", "name": "Ground Left Wing Corridor", "floor": "ground", "type": "corridor", "svg_id": "node-g-cor-left", "department": "common"},
        # node-g-cor-main exists
        {"id": "node-g-cor-right", "name": "Ground Right Wing Corridor", "floor": "ground", "type": "corridor", "svg_id": "node-g-cor-right", "department": "common"},
        {"id": "node-f1-cor-left", "name": "First Floor Left Wing Corridor", "floor": "first", "type": "corridor", "svg_id": "node-f1-cor-left", "department": "common"},
        # node-f1-cor-main exists
        {"id": "node-f1-cor-right", "name": "First Floor Right Wing Corridor", "floor": "first", "type": "corridor", "svg_id": "node-f1-cor-right", "department": "common"},
    ]
    
    existing_ids = {n['id'] for n in nodes}
    for bn in backbone_defs:
        if bn['id'] not in existing_ids:
            nodes.append(bn)
            print(f"Added node: {bn['id']}")
            
    with open(NODES_PATH, 'w') as f:
        json.dump({"nodes": nodes}, f, indent=2)
    
    # 3. Load Edges & Map Room -> Location (Wing)
    with open(EDGES_PATH, 'r') as f:
        edges_data = json.load(f)
    edges = edges_data.get('edges', [])
    
    # Read CSV for Wing info
    room_wing_map = {} # room_number -> "Left" | "Right" | "Central" | ...
    # Also map Name -> Wing
    name_wing_map = {}
    
    # Mapping ID from CSV requires some fuzzy logic or assumption.
    # rebuild_database.py logic: id = prefix + room_num.lower()
    # We can try to build a map of ID -> Wing based on Name/Number logic.
    # Faster: Iterate the nodes in nodes.json, find matching row in CSV by Name or Num.
    
    # Load CVS
    csv_rows = []
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
             csv_rows.append(row)

    # 4. Refine Edges
    # Logic:
    # - Connect Backbone: Left <-> Main <-> Right (Weight 15 roughly?)
    # - For each edge (Room <-> Corridor):
    #   - If Name/Landmark implies Left -> Reconnect to Left Node
    #   - If Name/Landmark implies Right -> Reconnect to Right Node
    #   - Else keep Main.
    
    # Add Backbone Edges
    backbone_edges = [
        ("node-g-cor-left", "node-g-cor-main", 15),
        ("node-g-cor-main", "node-g-cor-right", 15),
        ("node-g-cor-left", "node-g-cor-side", 10), # Side is likely Left-ish? Or parallel?
        # Assuming Side is parallel to main, or extension. Let's keep side connected to main/left.
        # Check CSV "Left Wing" -> Side?
        # Let's assume Side is distinct.
        ("node-f1-cor-left", "node-f1-cor-main", 15),
        ("node-f1-cor-main", "node-f1-cor-right", 15),
        # ("node-f1-cor-left", "node-f1-cor-side", 10),
    ]
    
    for u, v, w in backbone_edges:
        # Check if exists
        e_exists = any((e.get('from')==u and e.get('to')==v) or (e.get('from')==v and e.get('to')==u) for e in edges)
        if not e_exists:
            edges.append({"from": u, "to": v, "weight": w})
            print(f"Added backbone edge: {u} <-> {v}")

    # Helper to find Wing
    def get_wing(node_id, node_name):
        # Find in CSV
        # Room ID format: type-num
        # Try matching Name first
        for row in csv_rows:
            if row['Room Name'] == node_name:
                return row['Landmark Notes']
            
            # Try Room Number match
            # ID: room-001 -> 001
            # CSV: 001
            # careful with split
            parts = node_id.split('-')
            if len(parts) >= 2:
                num = parts[-1]
                if row['Room Number'] == num:
                    return row['Landmark Notes']
                if row['Room Number'] == num.upper(): # 013-A
                    return row['Landmark Notes']
        return "Unknown"

    count_moved = 0
    # Iterate edges, modify Room <-> Main connections
    new_edges = []
    for e in edges:
        u, v = e.get('from'), e.get('to')
        
        # Determine which is room, which is corridor
        room_id, cor_id = None, None
        if "node-g-cor-main" in [u, v]:
            cor_id = "node-g-cor-main"
            room_id = u if u != cor_id else v
        elif "node-f1-cor-main" in [u, v]:
            cor_id = "node-f1-cor-main"
            room_id = u if u != cor_id else v
        # Also check 'side' corridor reconnections? 
        # User said "corridore is big". Side corridor might be specific.
        # Let's stick to Main splitting.
        
        if room_id and cor_id:
            # Check if this room should be moved to Left/Right
            # Find node details
            room_node = next((n for n in nodes if n['id'] == room_id), None)
            if room_node:
                wing = get_wing(room_id, room_node['name'])
                target_cor = cor_id # Default
                
                if "Left" in wing:
                    target_cor = cor_id.replace("main", "left")
                elif "Right" in wing:
                    target_cor = cor_id.replace("main", "right")
                
                if target_cor != cor_id:
                    # Reroute
                    e['from'] = room_id
                    e['to'] = target_cor
                    # e['weight'] = 5 # Keep original weight
                    print(f"Moved {room_node['name']} ({wing}) to {target_cor}")
                    count_moved += 1
        
        new_edges.append(e)

    # Save
    with open(EDGES_PATH, 'w') as f:
        json.dump({"edges": new_edges}, f, indent=2)
    print(f"Topology refined. Moved {count_moved} connections.")

if __name__ == "__main__":
    refine_topology()
