import json
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAFF_MAP_PATH = os.path.join(BASE_DIR, "src", "data", "staff_to_room_map.json")
FACULTY_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "faculty.json")
ROOMS_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")

def update_faculty_data():
    print("Reading Staff Map...")
    with open(STAFF_MAP_PATH, 'r') as f:
        staff_map = json.load(f)

    print("Reading Rooms Data for ID lookup...")
    with open(ROOMS_JSON_PATH, 'r') as f:
        rooms_data = json.load(f)

    # Create a quick lookup for Room Number -> Room ID
    # Normalize room numbers to remove spaces/slashes for better matching if needed
    room_lookup = {}
    for room in rooms_data['rooms']:
        # Store multiple variations if necessary, or just exact match
        r_num = room['room_number'].strip()
        room_lookup[r_num] = room
        # Also handle B5 vs B/5
        room_lookup[r_num.replace("/", "")] = room
        room_lookup[r_num.replace(" ", "")] = room

    faculty_list = []
    
    for staff in staff_map:
        room_num = staff.get('assigned_room_number', 'UNASSIGNED')
        
        # Try to find the location ID
        location_id = "unknown"
        clean_room_num = room_num.replace("/", "").replace(" ", "")
        
        # Priority 1: Exact Match in lookup
        if room_num in room_lookup:
            location_id = room_lookup[room_num]['id']
        elif clean_room_num in room_lookup:
            location_id = room_lookup[clean_room_num]['id']
        
        faculty_obj = {
            "id": f"fac-{len(faculty_list)+1}",
            "name": staff['full_name'],
            "designation": staff['designation'],
            "department": staff['department'],
            "room_number": room_num,
            "location_id": location_id,
            "metadata": {
                 "verified": "yes" if location_id != "unknown" else "no"
            }
        }
        faculty_list.append(faculty_obj)

    # Write to faculty.json
    with open(FACULTY_JSON_PATH, 'w') as f:
        json.dump({"faculty": faculty_list}, f, indent=2)
    
    print(f"Updated faculty.json with {len(faculty_list)} entries.")
    print(f"Verified room links: {sum(1 for f in faculty_list if f['location_id'] != 'unknown')}")

if __name__ == "__main__":
    update_faculty_data()
