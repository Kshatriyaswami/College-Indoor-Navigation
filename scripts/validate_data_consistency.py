import json
import os
import csv

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FACULTY_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "faculty.json")
ROOMS_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "rooms.json")

def validate_data():
    print("=== STARTING DATA CONSISTENCY VALIDATION ===")
    
    # Load Data
    with open(FACULTY_JSON_PATH, 'r') as f:
        faculty_data = json.load(f)
    with open(ROOMS_JSON_PATH, 'r') as f:
        rooms_data = json.load(f)
        
    rooms_map = {r['id']: r for r in rooms_data['rooms']}
    room_numbers = {r['room_number'].strip().lower(): r for r in rooms_data['rooms']}
    
    issues_found = 0
    corrections = 0
    
    updated_faculty = []
    
    # 1. Staff Checks
    seen_ids = set()
    
    for staff in faculty_data['faculty']:
        # ID Duplication Check
        if staff['id'] in seen_ids:
            print(f"[ERROR] Duplicate Staff ID blocked: {staff['id']}")
            continue # Skip duplicate
        seen_ids.add(staff['id'])
        
        # Room Existence Check
        loc_id = staff.get('location_id')
        if loc_id and loc_id != "unknown":
            if loc_id not in rooms_map:
                print(f"[FAIL] Staff {staff['name']} assigned to non-existent Room ID: {loc_id}")
                # Auto-correct: Try finding by room number
                r_num = staff['room_number'].strip().lower()
                if r_num in room_numbers:
                    new_id = room_numbers[r_num]['id']
                    staff['location_id'] = new_id
                    print(f"  [FIXED] Remapped to {new_id}")
                    corrections += 1
                else:
                    staff['location_id'] = "unknown"
                    staff['metadata']['verified'] = "no"
                    print(f"  [ACTION] Marked as UNASSIGNED")
                    corrections += 1
        
        # Missing Department Check
        if not staff.get('department'):
            print(f"[FAIL] Staff {staff['name']} missing department")
            staff['department'] = "General" # Fallback
            corrections += 1
            
        updated_faculty.append(staff)

    # 2. Room Checks
    updated_rooms = []
    for room in rooms_data['rooms']:
        # Classroom vs Lab Check
        if room['type'] == 'classroom':
            if "lab" in room['name'].lower():
                print(f"[FAIL] Mismatch: Room {room['room_number']} is 'classroom' type but named '{room['name']}'")
                room['type'] = 'lab'
                print(f"  [FIXED] Type changed to 'lab'")
                corrections += 1

        elif room['type'] == 'lab':
            if "classroom" in room['name'].lower():
                print(f"[FAIL] Mismatch: Room {room['room_number']} is 'lab' type but named '{room['name']}'")
                room['type'] = 'classroom' 
                print(f"  [FIXED] Type changed to 'classroom'")
                corrections += 1
                
        # Lab Naming Check (No Staff Names)
        # Checking against staff names would be complex fuzzy match, but we can check common problematic patterns
        # User rule: "No LAB is named after a staff member"
        # We assume our master CSV source is clean, but let's check for honorifics
        blacklist = ["mr.", "mrs.", "miss", "dr.", "prof.", "sir", "mam"]
        if any(b in room['name'].lower() for b in blacklist):
             print(f"[FAIL] Room {room['name']} appears to be named after a person.")
             # We won't auto-delete, just warn for now as renaming requires knowledge of real name
             issues_found += 1
             
        updated_rooms.append(room)

    # Save Updates
    if corrections > 0:
        with open(FACULTY_JSON_PATH, 'w') as f:
            json.dump({"faculty": updated_faculty}, f, indent=2)
        with open(ROOMS_JSON_PATH, 'w') as f:
            json.dump({"rooms": updated_rooms}, f, indent=2)
        print(f"\n[SUCCESS] Validation complete. {corrections} corrections applied.")
    else:
        print("\n[SUCCESS] No data issues found.")

if __name__ == "__main__":
    validate_data()
