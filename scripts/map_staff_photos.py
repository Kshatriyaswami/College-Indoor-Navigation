import os
import shutil
import json
import difflib

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DATA_DIR = os.path.join(BASE_DIR, "src", "data")
PUBLIC_IMG_DIR = os.path.join(BASE_DIR, "public", "images", "staff")
FACULTY_JSON_PATH = os.path.join(BASE_DIR, "src", "data", "faculty.json")

# Map Directory Names in src/data to Department Names in faculty.json
# Key: Folder Name, Value: JSON Department Name partial match
DIR_MAP = {
    "Computer": "Computer Technology",
    "Civil department": "Civil Engineering",
    "Entc department": "Electronics & Telecommunication",
    "Mech": "Mechanical Engineering"
}

def setup_images():
    # 1. Ensure target directory exists
    if not os.path.exists(PUBLIC_IMG_DIR):
        os.makedirs(PUBLIC_IMG_DIR)
        print(f"Created {PUBLIC_IMG_DIR}")

    # 2. Iterate source folders and move to public
    # We will normalize folder names in public to be safe (no spaces)
    # e.g. "Civil department" -> "civil"
    
    dept_folder_map = {} # Maps json Dept Name -> Public Folder Name

    for src_folder, json_dept in DIR_MAP.items():
        src_path = os.path.join(SRC_DATA_DIR, src_folder)
        if os.path.exists(src_path):
            # clean name
            clean_name = src_folder.lower().replace(" department", "").replace(" ", "_")
            dest_path = os.path.join(PUBLIC_IMG_DIR, clean_name)
            
            # Copy/Move
            if os.path.exists(dest_path):
                shutil.rmtree(dest_path) # Clean replace
            shutil.copytree(src_path, dest_path)
            print(f"Copied {src_folder} -> {clean_name}")
            
            dept_folder_map[json_dept] = clean_name
        else:
            print(f"Warning: Source folder {src_folder} not found in src/data")

    return dept_folder_map

def map_photos(dept_folder_map):
    with open(FACULTY_JSON_PATH, 'r') as f:
        data = json.load(f)
        
    faculty_list = data['faculty']
    updates = 0
    
    for staff in faculty_list:
        dept = staff['department']
        
        # Find corresponding folder
        # We need flexible matching because faculty.json says "Computer Technology" 
        # but our map keys are exact from DIR_MAP values.
        
        folder_name = None
        for key, val in dept_folder_map.items():
            if key == dept: # Exact match from our manual map
                folder_name = val
                break
        
        if not folder_name:
            continue
            
        # List files in that folder
        folder_path = os.path.join(PUBLIC_IMG_DIR, folder_name)
        if not os.path.exists(folder_path): continue
        
        files = os.listdir(folder_path)
        
        # Fuzzy Match Name
        # Staff Name: "Mrs. Sheetal N. Gosavi"
        # File Name: "gosavi mam.jpg"
        
        # Simplify staff name for matching
        # Remove titles
        titles = ["Mr.", "Mrs.", "Ms.", "Dr.", "Miss", "Prof."]
        clean_name = staff['name']
        for t in titles:
            clean_name = clean_name.replace(t, "")
        clean_name = clean_name.strip().lower() # "sheetal n. gosavi"
        
        # Tokenize
        name_parts = clean_name.replace(".", "").split()
        # usually last name is distinct, or first name
        
        best_match = None
        highest_score = 0
        
        for fname in files:
            lower_fname = fname.lower()
            score = 0
            
            # Check for generic matches of parts
            matched_parts = 0
            for part in name_parts:
                if len(part) > 2 and part in lower_fname:
                    matched_parts += 1
            
            if matched_parts > 0:
                # Calculate simple ratio
                # Bonus if multiple parts match
                score = matched_parts * 10
                
                # Deduct if file has extra unrelated words? No, "mam" "sir" are common
                # Use difflib for finer grain if needed, but manual token match is usually better for "surname sir.jpg"
                
                if score > highest_score:
                    highest_score = score
                    best_match = fname
        
        if best_match and highest_score > 0:
            # Construct URL
            # /images/staff/computer/zambre_sir.jpg
            if folder_name and best_match:
                 staff['image'] = f"/images/staff/{folder_name}/{best_match}"
                 updates += 1
                 print(f"Mapped {staff['name']} -> {staff['image']}")
        else:
             print(f"No photo found for {staff['name']} in {folder_name}")

    # Save
    with open(FACULTY_JSON_PATH, 'w') as f:
        json.dump({"faculty": faculty_list}, f, indent=2)
    print(f"Total photos mapped: {updates}")

if __name__ == "__main__":
    folder_map = setup_images()
    map_photos(folder_map)
