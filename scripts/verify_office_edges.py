from backend.app import app
from src.utils.PathfindingEngine import pathfinder # Wait, PathfindingEngine is TS.
# I need to test Python backend or just rely on manual test?
# The user screenshot showed frontend "Route Error".
# Frontend uses `PathfindingEngine.ts` which loads `edges.json`.
# If `edges.json` is updated, frontend should work after reload.
# I can verify `edges.json` content has the new edges.

import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EDGES_PATH = os.path.join(BASE_DIR, "src", "data", "edges.json")

with open(EDGES_PATH, 'r') as f:
    data = json.load(f)

edges = data['edges']
# Check specifically for office-023a
targets = ["office-023a", "office-023", "corridor-gwait"]
found = 0
for t in targets:
    # Check if 't' is present in any edge 'to' or 'from'
    present = any(e.get('from') == t or e.get('to') == t for e in edges)
    if present:
        print(f"Node {t} is connected.")
        found += 1
    else:
        print(f"Node {t} is NOT connected.")

if found == len(targets):
    print("Optimization: Office Cluster Connected.")
else:
    print("Optimization: Failed.")
