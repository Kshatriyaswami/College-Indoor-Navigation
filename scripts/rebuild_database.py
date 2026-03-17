import csv
import json
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # Go up one level from scripts/
CSV_PATH = os.path.join(BASE_DIR, "src", "data", "SNJB_Master_Room_List_FINAL.csv")
ROOMS_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")
DEPARTMENTS_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "departments.json")
NODES_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "nodes.json")

# Mappings
DEPT_MAP = {
    "Mechanical Engineering": "mech-eng",
    "Electronics & Telecommunication": "entc-eng",
    "Electronics & Telecommunication": "entc-eng", # Handle potential variations if any
    "Computer Technology": "computer-eng",
    "Computer Engineering": "computer-eng",
    "Civil Engineering": "civil-eng",
    "Administration": "admin-office",
    "General": "common",
    "Science & Humanities": "sci-hum"
}

TYPE_MAP = {
    "CLASSROOM": "classroom",
    "LAB": "lab",
    "OFFICE": "office",
    "HOD_CABIN": "office", # HOD Cabin is a type of office for general classification, or keep distinctive? User said "HOD_CABIN" in classification. Let's use specific types if supported, else "office".
    "STAFF_ROOM": "office",
    "WORKSHOP": "lab",
    "AUDITORIUM": "amenity",
    "LIBRARY": "amenity",
    "TOILET": "amenity",
    "LIFT": "amenity",
    "STAIRS": "amenity",
    "PASSAGE": "corridor",
    "STORE": "utility",
    "UTILITY": "utility"
}

# Helper to generate ID
def generate_id(room_type, room_num, dept_id):
    # Sanitize room number (remove / or space)
    clean_num = room_num.lower().replace("/", "").replace(" ", "").replace("-", "")
    
    prefix = "room"
    if room_type == "LAB": prefix = "lab"
    elif room_type in ["OFFICE", "HOD_CABIN", "STAFF_ROOM"]: prefix = "office"
    elif room_type == "LIBRARY": return "room-library"
    elif room_type == "AUDITORIUM": return f"auditorium-{clean_num}"
    elif room_type == "TOILET": return f"toilet-{clean_num}"
    
    return f"{prefix}-{clean_num}"

def update_database():
    print("Reading CSV...")
    rooms_list = []
    
    # ensure admin-office is in departments
    with open(DEPARTMENTS_JSON_PATH, 'r') as f:
        dept_data = json.load(f)
        
    existing_depts = [d['id'] for d in dept_data['departments']]
    if "admin-office" not in existing_depts:
        dept_data['departments'].append({"id": "admin-office", "name": "General Administration"})
    
    with open(DEPARTMENTS_JSON_PATH, 'w') as f:
        json.dump(dept_data, f, indent=4)
        print("Updated departments.json")

    # Read CSV
    with open(CSV_PATH, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row['Room Number']: continue # Skip empty lines
            
            floor_raw = row['Floor'].strip()
            room_num = row['Room Number'].strip()
            room_name = row['Room Name'].strip()
            room_type_raw = row['Room Type'].strip()
            dept_raw = row['Department'].strip()
            
            # Derived values
            floor = floor_raw.lower()
            dept_id = DEPT_MAP.get(dept_raw, "common")
            json_type = TYPE_MAP.get(room_type_raw, "classroom")
            
            # Generate ID
            # Special case for sensitive IDs that might be referenced elsewhere?
            # We will use a consistent generation strategy.
            new_id = generate_id(room_type_raw, room_num, dept_id)
            
            # Construct Room Object
            room_obj = {
                "id": new_id,
                "name": room_name if room_name else f"Room {room_num}",
                "room_number": room_num,
                "department_id": dept_id,
                "floor": floor,
                "type": json_type,
                "svg_id": new_id, # Assuming SVG IDs match this logical ID
                "metadata": {
                    "raw_type": room_type_raw
                }
            }
            
            rooms_list.append(room_obj)

    # Write to rooms.json
    with open(ROOMS_JSON_PATH, 'w') as f:
        json.dump({"rooms": rooms_list}, f, indent=2)
    print(f"Updated rooms.json with {len(rooms_list)} entries.")

    # Update nodes.json - We need to Sync this because Navigation uses Nodes.
    # We will OVERWRITE non-passage nodes with our accurate room list.
    # But we must PRESERVE passages/stairs/lifts that might not be in the CSV (or assume CSV has them?)
    # The prompt says: "nodes = rooms, stairs, lift, passages".
    # The CSV currently has Rooms/Labs/Offices. It might NOT have passages.
    # So we should MERGE: Keep existing 'corridor'/'junction' nodes, but REPLACE all 'room'/'lab' nodes with new data.
    
    with open(NODES_JSON_PATH, 'r') as f:
        nodes_data = json.load(f)
        
    valid_nodes = []
    
    # 1. Keep infrastructure nodes (corridors, stairs, lifts, junctions)
    for node in nodes_data.get('nodes', []):
        if node.get('type') in ['corridor', 'junction', 'stairs', 'lift', 'entrance']:
            valid_nodes.append(node)
            
    # 2. Add new rooms as nodes
    for room in rooms_list:
        node_obj = {
            "id": room['id'],
            "name": room['name'],
            "floor": room['floor'],
            "type": room['type'],
            "svg_id": room['svg_id'],
            "department": room['department_id'],
            # Neighbors? We lose edge data if we blindly create nodes. 
            # Ideally, edges.json defines connections. 
            # If IDs change, edges break. 
            # CRITICAL: We tried to preserve IDs like 'room-001' -> 'room-001'.
            # If generated IDs match existing usage, edges remain valid.
        }
        valid_nodes.append(node_obj)
        
    with open(NODES_JSON_PATH, 'w') as f:
        json.dump({"nodes": valid_nodes}, f, indent=2)
    print(f"Updated nodes.json. Total nodes: {len(valid_nodes)}")

if __name__ == "__main__":
    update_database()
