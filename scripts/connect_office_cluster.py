import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOMS_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

def connect():
    print(f"Reading rooms from {ROOMS_PATH}")
    with open(ROOMS_PATH, 'r') as f:
        rooms = json.load(f)['rooms']
    
    # Map Name -> ID (Caution: Last writer wins for duplicate names like 'Classroom')
    name_to_id = {r['name']: r['id'] for r in rooms}
    all_ids = set(r['id'] for r in rooms)
    
    print(f"Loaded {len(all_ids)} rooms.")
    
    print(f"Reading edges from {EDGES_PATH}")
    with open(EDGES_PATH, 'r') as f:
        edges_data = json.load(f)
    edges = edges_data.get('edges', [])
    
    def add_edge(u, v, w=5):
        if not u or not v:
            print(f"Skipping edge {u} <-> {v} (Node missing)")
            return
        # check exist
        if any((e.get('from')==u and e.get('to')==v) or (e.get('from')==v and e.get('to')==u) for e in edges):
            print(f"Edge exists: {u} <-> {v}")
            return
        edges.append({"from": u, "to": v, "weight": w})
        print(f"Added: {u} <-> {v}")

    # 1. Named Connections (Offices, Unique Labs)
    name_pairs = [
        # Office Cluster (Previously Fixed)
        ("Waiting Hall", "node-g-cor-main"),
        ("Student Section Office", "Waiting Hall"),
        ("SOM/MOS Lab", "Waiting Hall"),
        ("Vice Principal Office", "Student Section Office"),
        ("TPO Office", "Student Section Office"),
        ("Principal Office", "node-g-cor-main"),
        ("Administration Office", "node-g-cor-main"),
        ("CTSM Lab", "node-g-cor-main"),
        ("Pantry", "CTSM Lab"),
        ("Conference Room", "node-g-cor-main"),
        ("Library", "node-g-cor-main"),
        ("HOD Civil Office", "node-g-cor-main"),
        ("HOD Mechanical Office", "node-g-cor-main"),
        
        # Missing Labs (Ground Floor)
        ("MCQ Lab", "node-g-cor-side"),
        ("CAD Lab", "node-g-cor-side"),
        ("Thermal Engineering Lab", "node-g-cor-side"),
        ("RAC Lab", "node-g-cor-side"),
        ("TOM Lab", "node-g-cor-side"),
        ("Bosch Lab", "node-g-cor-side"),
        ("PHE Lab", "node-g-cor-main"),
        ("Chemistry Lab", "node-g-cor-main"),
        
        # Missing Labs/Offices (First Floor - ENTC/Comp)
        ("Analog Electronics Lab", "node-f1-cor-side"),
        ("Measurement & Control Lab", "node-f1-cor-side"),
        ("Communication Lab", "node-f1-cor-side"),
        ("Digital & Microcontroller Lab", "node-f1-cor-side"),
        ("Electrical Lab", "node-f1-cor-main"),
        ("Hardware Lab", "node-f1-cor-main"),
        ("Microprocessor Lab", "node-f1-cor-main"),
        ("Network & Internet Lab", "node-f1-cor-main"),
        ("Digital & Unix Lab", "node-f1-cor-main"),
        ("Basic Electronics Lab", "node-f1-cor-main"),
        ("Software Testing Lab", "node-f1-cor-main"),
        ("Programming Lab", "node-f1-cor-main"),
        ("HOD Cabin", "node-f1-cor-main"), # Comp HOD
        ("HOD ENTC Office", "node-f1-cor-main"),
    ]
    
    for start_name, end_target in name_pairs:
        u = name_to_id.get(start_name)
        v = name_to_id.get(end_target) if end_target in name_to_id else end_target
        
        if not u:
            print(f"Could not find ID for room: '{start_name}'")
        else:
            add_edge(u, v)

    # 2. Direct ID Connections (For Duplicates/Basement)
    id_pairs = [
        ("room-028", "node-g-cor-side"),
        ("room-029", "node-g-cor-side"),
        ("room-b1", "node-b-cor-main"),
        ("lab-b2", "node-b-cor-main"),
        ("lab-b5", "node-b-cor-main"),
        ("store-b4", "node-b-cor-main"),
        ("room-101", "node-f1-cor-side"), # Explicit connect just in case
        ("room-110", "node-f1-cor-main"),
        ("room-111", "node-f1-cor-main"),
    ]

    for u, v in id_pairs:
        if u in all_ids:
            add_edge(u, v)
        elif u.replace("room-", "class-") in all_ids: # fallback if 'class' prefix used
             add_edge(u.replace("room-", "class-"), v)
        else:
            # Try finding by loose match for debugging
            pass

    with open(EDGES_PATH, 'w') as f:
        json.dump({"edges": edges}, f, indent=2)
    print("Graph saved with all lab connections.")

if __name__ == "__main__":
    connect()
