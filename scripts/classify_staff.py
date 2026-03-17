import json
import os

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACULTY_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "faculty.json")
ROOMS_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")

def assign_staff_type():
    print("Reading Faculty Data...")
    with open(FACULTY_JSON_PATH, 'r') as f:
        faculty_data = json.load(f)

    # Load rooms for context (to check if room is lab/HOD cabin/etc)
    # We will build a map of location_id -> room_type for verification
    with open(ROOMS_JSON_PATH, 'r') as f:
        rooms_data = json.load(f)
        
    room_type_map = {r['id']: r['type'] for r in rooms_data['rooms']}
    
    updated_faculty = []
    
    for staff in faculty_data['faculty']:
        desig = staff['designation'].lower()
        loc_id = staff['location_id']
        room_type = room_type_map.get(loc_id, "unknown")
        
        # Default Logic
        staff_type = "FACULTY"
        
        # 1. HOD Logic
        if "head of department" in desig or "hod" in desig:
            staff_type = "HOD"
            
        # 2. Technician / Instructor Logic
        elif "instructor" in desig or "laboratory assistance" in desig or "librarian" in desig:
            staff_type = "TECHNICIAN"
            
        # 3. Lab Incharge Logic (If not HOD and linked to a LAB)
        elif room_type == "lab" and staff_type == "FACULTY":
            staff_type = "LAB_INCHARGE"
            
        staff["staff_type"] = staff_type
        updated_faculty.append(staff)

    # Write back
    with open(FACULTY_JSON_PATH, 'w') as f:
        json.dump({"faculty": updated_faculty}, f, indent=2)
        
    print(f"Updated faculty.json with staff_type classifications.")
    print("Sample classifications:")
    for f in updated_faculty[:5]:
        print(f"  {f['name']} -> {f['staff_type']}")

if __name__ == "__main__":
    assign_staff_type()
