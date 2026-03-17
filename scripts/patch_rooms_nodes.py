
import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # src/data/..
ROOMS_PATH = r"c:\Sam\College indoor Navigation\src\data\rooms.json"
NODES_PATH = r"c:\Sam\College indoor Navigation\src\data\nodes.json"

new_rooms = [
    {
       "id": "office-206a",
       "name": "Prasanna Nikam Cabin (206)",
       "room_number": "206-A",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "office",
       "svg_id": "room-206",
       "metadata": { "raw_type": "OFFICE", "note": "Wall to toilet" }
    },
    {
       "id": "office-206b",
       "name": "V. Patil Cabin (206)",
       "room_number": "206-B",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "office",
       "svg_id": "room-206",
       "metadata": { "raw_type": "OFFICE", "note": "Wall to store" }
    },
    {
       "id": "office-209",
       "name": "Faculty Room",
       "room_number": "209",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "office",
       "svg_id": "office-209",
       "metadata": { "raw_type": "OFFICE", "dimensions": "3.56 x 7.44" }
    },
    {
       "id": "office-210",
       "name": "F.Y. Coordinator",
       "room_number": "210",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "office",
       "svg_id": "office-210",
       "metadata": { "raw_type": "OFFICE", "dimensions": "4.86 x 3.83" }
    },
    {
       "id": "room-200",
       "name": "Computer Center",
       "room_number": "200",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "lab",
       "svg_id": "room-200",
       "metadata": { "raw_type": "LAB", "dimensions": "7.04 x 8.35" }
    },
    {
       "id": "room-200b",
       "name": "Computer Center (B)",
       "room_number": "200",
       "department_id": "computer-eng",
       "floor": "second",
       "type": "lab",
       "svg_id": "room-200b",
       "metadata": { "raw_type": "LAB", "dimensions": "7.04 x 8.35" }
    }
]

# Update Rooms
with open(ROOMS_PATH, 'r') as f:
    rooms_data = json.load(f)

# Convert to dict for easier update/dedup
room_dict = {r['id']: r for r in rooms_data['rooms']}

# Remove old generic lab-206 if it exists
if 'lab-206' in room_dict:
    del room_dict['lab-206']

# Add/Update new rooms
for r in new_rooms:
    room_dict[r['id']] = r

rooms_data['rooms'] = list(room_dict.values())

with open(ROOMS_PATH, 'w') as f:
    json.dump(rooms_data, f, indent=2)
print("Updated rooms.json")


# Update Nodes
with open(NODES_PATH, 'r') as f:
    nodes_data = json.load(f)

node_dict = {n['id']: n for n in nodes_data['nodes']}

# Remove old node if exists
if 'lab-206' in node_dict:
    del node_dict['lab-206']

# Add new nodes from new rooms
for r in new_rooms:
    node_obj = {
        "id": r['id'],
        "name": r['name'],
        "floor": r['floor'],
        "type": r['type'],
        "svg_id": r['svg_id'],
        "department": r['department_id'],
        "neighbors": [] # Neighbors need to be re-calculated or manually added? 
        # For now, we add them as isolated nodes to ensure they exist. 
        # Ideally, refine_topology or similar would link them.
    }
    node_dict[r['id']] = node_obj

nodes_data['nodes'] = list(node_dict.values())

with open(NODES_PATH, 'w') as f:
    json.dump(nodes_data, f, indent=2)
print("Updated nodes.json")
