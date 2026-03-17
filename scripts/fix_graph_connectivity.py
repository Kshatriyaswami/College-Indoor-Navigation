import json
import os
import difflib

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NODES_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def fix_edges():
    print("Loading nodes...")
    with open(NODES_PATH, 'r') as f:
        nodes_data = json.load(f)
    
    valid_ids = {n['id'] for n in nodes_data['nodes']}
    # Create a mapping of "normalized" ID -> Real ID for fuzzy matching
    # e.g. "room126" -> "lab-126"
    normalized_map = {}
    for nid in valid_ids:
        norm = nid.replace("-", "").replace("_", "").lower()
        normalized_map[norm] = nid

        # Also map "room-126" -> "lab-126" if number matches
        # This is specific to our recent renaming of room->lab
        parts = nid.split('-')
        if len(parts) >= 2:
            # key: "126", value: "lab-126"
            # But wait, "126" could be room or lab? 
            # In our data, unique numbers usually mean unique rooms.
            num_part = parts[-1] 
            normalized_map[num_part] = nid
            
    print(f"Loaded {len(valid_ids)} valid nodes.")

    print("Loading edges...")
    with open(EDGES_PATH, 'r') as f:
        edges_data = json.load(f)
        
    edges = edges_data.get('edges', [])
    fixed_count = 0
    broken_count = 0
    new_edges = []
    
    for edge in edges:
        u = edge.get('from')
        v = edge.get('to')
        w = edge.get('weight', 1)
        
        # Check U
        if u not in valid_ids:
            # Try to fix
            norm_u = u.replace("-", "").replace("_", "").lower()
            num_u = u.split('-')[-1]
            
            if norm_u in normalized_map:
                u = normalized_map[norm_u]
                fixed_count += 1
            elif num_u in normalized_map:
                u = normalized_map[num_u]
                fixed_count += 1
            else:
                 # Try swapping prefix room <-> lab
                if u.startswith("room-"):
                    alt = u.replace("room-", "lab-")
                    if alt in valid_ids: u = alt; fixed_count += 1
                elif u.startswith("lab-"):
                    alt = u.replace("lab-", "room-")
                    if alt in valid_ids: u = alt; fixed_count += 1
        
        # Check V
        if v not in valid_ids:
            norm_v = v.replace("-", "").replace("_", "").lower()
            num_v = v.split('-')[-1]
            
            if norm_v in normalized_map:
                v = normalized_map[norm_v]
                fixed_count += 1
            elif num_v in normalized_map:
                v = normalized_map[num_v]
                fixed_count += 1
            else:
                if v.startswith("room-"):
                    alt = v.replace("room-", "lab-")
                    if alt in valid_ids: v = alt; fixed_count += 1
                elif v.startswith("lab-"):
                    alt = v.replace("lab-", "room-")
                    if alt in valid_ids: v = alt; fixed_count += 1
                    
        # Final Check
        if u in valid_ids and v in valid_ids:
            edge['from'] = u
            edge['to'] = v
            new_edges.append(edge)
        else:
            print(f"Broken edge removed: {edge['from']} -> {edge['to']}")
            broken_count += 1
            
    # Save
    with open(EDGES_PATH, 'w') as f:
        json.dump({"edges": new_edges}, f, indent=2)
        
    print(f"Graph Repair Complete.")
    print(f"  Fixed references: {fixed_count}")
    print(f"  Removed broken edges: {broken_count}")
    print(f"  Total valid edges: {len(new_edges)}")

if __name__ == "__main__":
    fix_edges()
