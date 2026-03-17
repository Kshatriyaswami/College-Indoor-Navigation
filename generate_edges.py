
import json

edges = []

def add_edge(u, v, w=1.0):
    edges.append({"from": u, "to": v, "weight": w})

# Vertical Connections
floors = ["b", "g", "f1", "f2", "f3"]
for i in range(len(floors)-1):
    f_curr = floors[i]
    f_next = floors[i+1]
    add_edge(f"node-{f_curr}-stair", f"node-{f_next}-stair", 2.0)
    add_edge(f"node-{f_curr}-lift", f"node-{f_next}-lift", 1.0)

# Basement Connections
add_edge("node-b-ent-main", "node-b-cor-main")
add_edge("node-b-cor-main", "node-b-stair")
add_edge("node-b-cor-main", "node-b-lift")
for r in ["room-b01", "room-b02", "room-b03", "room-b04", "room-b05"]:
    add_edge("node-b-cor-main", r)

# Ground Connections
add_edge("node-g-ent-main", "node-g-cor-main")
add_edge("node-g-cor-main", "node-g-cor-side")
add_edge("node-g-cor-side", "node-g-stair")
add_edge("node-g-cor-side", "node-g-lift")

# Left Wing
for r in ["room-001", "room-002", "lab-003", "hod-mech-004", "faculty-005"]:
    add_edge("node-g-cor-side", r)

# Horizontal Row
for r in ["lab-som-007", "store-008", "lab-phe-009", "lab-chem-010", "office-principal", "office-main-012", "lab-ctsm-013a"]:
    add_edge("node-g-cor-main", r)

# Bottom Row
for r in ["edp-026a", "lab-survey-025", "lab-auto-024", "office-student-023", "lab-sommos-022"]:
    add_edge("node-g-cor-main", r)

add_edge("node-g-cor-main", "room-library")

# First Floor Connections
add_edge("node-f1-cor-main", "node-f1-cor-side")
add_edge("node-f1-cor-side", "node-f1-stair")
add_edge("node-f1-cor-side", "node-f1-lift")

for r in ["room-101", "room-102", "lab-103", "lab-104", "lab-105"]:
    add_edge("node-f1-cor-side", r)

for r in ["room-115", "room-116", "room-109"]:
    add_edge("node-f1-cor-main", r)

add_edge("node-f1-cor-main", "hod-civil-123")

# Second Floor Connections
add_edge("node-f2-cor-main", "node-f2-cor-side")
add_edge("node-f2-cor-side", "node-f2-stair")
add_edge("node-f2-cor-side", "node-f2-lift")

for r in ["room-201", "lab-202", "faculty-203"]:
    add_edge("node-f2-cor-side", r)

for r in ["exam-204", "tp-205", "comp-center-209", "comp-center-210", "room-211", "room-212"]:
    add_edge("node-f2-cor-main", r)

# Third Floor Connections
add_edge("node-f3-cor-main", "node-f3-stair")
add_edge("node-f3-cor-main", "node-f3-lift")
add_edge("node-f3-cor-main", "auditorium-301")
add_edge("node-f3-cor-main", "room-reading-302")
add_edge("node-f3-cor-main", "room-med-304")

with open('src/data/edges.json', 'w') as f:
    json.dump({"edges": edges}, f, indent=2)
