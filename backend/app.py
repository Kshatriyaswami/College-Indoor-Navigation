import os
import json
import csv
import networkx as nx
import psycopg2
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "snjb_navigation")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

# Fallback Configuration
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visitor_logs.csv")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def ensure_visitor_table():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS visitor_logs (
                id SERIAL PRIMARY KEY,
                visitor_name VARCHAR(100) NOT NULL,
                visitor_address TEXT,
                visitor_mobile VARCHAR(20),
                entry_point VARCHAR(50) DEFAULT 'Main Entrance',
                entry_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        cur.close()
        conn.close()
        print("[SYSTEM] Visitor logs table ensured (DB Online).")
        return True
    except Exception as e:
        print(f"[SYSTEM] DB Connection Failed ({e}). Switching to CSV logging.")
        ensure_csv_file()
        return False

def ensure_csv_file():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["Timestamp", "Name", "Address", "Mobile", "Entry Point"])
        print("[SYSTEM] Created local visitor_logs.csv")

class NavigationEngine:
    def __init__(self):
        self.graph = nx.Graph()
        self.nodes_data = {}
        self.routing_mode = "STATIC" # Default until verified
        self.boot_status = "INITIALIZING"

    def load_graph(self):
        # 1. Clear current state
        self.graph = nx.Graph()
        self.nodes_data = {}
        
        # 2. Try Database first
        db_success = False
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, name, floor, type, svg_id, department FROM nodes")
            rows = cur.fetchall()
            for row in rows:
                nid, name, floor, ntype, svg, dept = row
                self.nodes_data[nid] = {"id": nid, "name": name, "floor": floor, "type": ntype, "svg_id": svg, "department": dept}
                self.graph.add_node(nid)

            cur.execute("SELECT from_node, to_node, weight FROM edges")
            for u, v, w in cur.fetchall():
                self.graph.add_edge(u, v, weight=w)
            
            cur.close()
            conn.close()
            db_success = True
            print("[BOOT] Graph loaded from PostgreSQL.")
        except Exception as e:
            print(f"[BOOT] DB Connection failed, using fallback. Error: {e}")

        # 3. Local JSON Fallback (Primary Routing Logic Source)
        try:
            base_path = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(base_path, "..", "src", "data")
            
            # Load Nodes & Rooms to ensure all searchable IDs are present
            loaded_count = 0
            for filename in ['nodes.json', 'rooms.json']:
                file_path = os.path.join(data_dir, filename)
                if os.path.exists(file_path):
                    with open(file_path, 'r') as f:
                        data = json.load(f)
                        items = data.get('nodes', []) or data.get('rooms', [])
                        for n in items:
                            nid = n['id']
                            if nid not in self.nodes_data:
                                self.nodes_data[nid] = {
                                    "id": nid, "name": n['name'], "floor": n['floor'],
                                    "type": n['type'], "svg_id": n['svg_id'],
                                    "department": n.get('department_id') or n.get('department', 'common')
                                }
                                self.graph.add_node(nid)
                                loaded_count += 1
            
            # Load Edges
            edges_path = os.path.join(data_dir, 'edges.json')
            if os.path.exists(edges_path):
                with open(edges_path, 'r') as f:
                    edges = json.load(f)['edges']
                    for e in edges:
                        self.graph.add_edge(e['from'], e['to'], weight=e['weight'])
                print(f"[BOOT] Loaded {len(self.graph.edges)} edges and {loaded_count} extra nodes from JSON.")
            
            # Even if DB failed, we can now route dynamically using JSON
            self.routing_mode = "DYNAMIC"
            self.boot_status = "READY"
        except Exception as e:
            print(f"[BOOT] JSON Fallback critically failed: {e}")
            self.routing_mode = "STATIC"
            self.boot_status = "FAIL"
        
        return True

    def get_shortest_path(self, start_id, end_id):
        if start_id not in self.graph or end_id not in self.graph:
            print(f"[ERROR] Node missing from graph: Start='{start_id}' End='{end_id}'")
            return None
        try:
            return nx.shortest_path(self.graph, source=start_id, target=end_id, weight='weight')
        except Exception as e:
            print(f"[ERROR] Pathfinding failed from {start_id} to {end_id}: {e}")
            return None

    def generate_steps(self, path):
        steps = []
        for i, node_id in enumerate(path):
            node = self.nodes_data.get(node_id)
            if not node: continue
            
            if i == 0:
                instruction = f"Start at {node['name']}."
            elif i == len(path) - 1:
                instruction = f"Arrive at your destination: {node['name']}."
            else:
                prev_node = self.nodes_data.get(path[i-1])
                # Provide floor change instructions
                if prev_node and node['floor'] != prev_node['floor']:
                    direction = "Go up" if self.get_floor_level(node['floor']) > self.get_floor_level(prev_node['floor']) else "Go down"
                    instruction = f"{direction} to the {node['floor']} floor via {node['name']}."
                elif node['type'] == 'junction':
                    instruction = f"At the junction, proceed via {node['name']}."
                elif node['type'] == 'corridor':
                    instruction = f"Continue through {node['name']}."
                else:
                    instruction = f"Pass by {node['name']}."

            steps.append({
                "id": f"step-{i+1}",
                "instruction": instruction,
                "focus": node["svg_id"],
                "floor": node["floor"]
            })
        return steps

    def get_floor_level(self, floor):
        levels = {"basement": -1, "ground": 0, "first": 1, "second": 2, "third": 3}
        return levels.get(floor.lower(), 0)

engine = NavigationEngine()

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": engine.boot_status,
        "mode": engine.routing_mode,
        "nodes": len(engine.nodes_data),
        "edges": len(engine.graph.edges) if hasattr(engine.graph, 'edges') else 0
    })

@app.route('/api/debug/path', methods=['GET'])
def debug_path():
    start = request.args.get('start')
    end = request.args.get('end')
    if not start or not end: return "Usage: /api/debug/path?start=ID&end=ID"
    
    path = engine.get_shortest_path(start, end)
    return jsonify({
        "start": start,
        "end": end,
        "exists": [start in engine.graph, end in engine.graph],
        "path": path,
        "nodes": len(engine.nodes_data)
    })

@app.route('/api/route', methods=['POST'])
def get_route():
    data = request.json
    start_id = data.get('start')
    end_id = data.get('end')

    if not start_id or not end_id:
        return jsonify({"error": "Missing points"}), 400

    # Ensure engine is ready
    if not engine.nodes_data:
        engine.load_graph()

    print(f"[NAV] Request: {start_id} -> {end_id}")
    path = engine.get_shortest_path(start_id, end_id)
    
    if not path:
        return jsonify({
            "error": "No reachable path found.", 
            "mode": "FAIL",
            "debug": {"start_exists": start_id in engine.graph, "end_exists": end_id in engine.graph}
        }), 404

    steps = engine.generate_steps(path)
    return jsonify({
        "status": "success",
        "mode": "DYNAMIC",
        "route": {"path": path, "steps": steps}
    })

@app.route('/api/visitor-log', methods=['POST'])
def log_visitor():
    data = request.json
    try:
        name = data.get('name')
        address = data.get('address', 'N/A')
        mobile = data.get('mobile', 'N/A')
        entry_point = data.get('entry_point', 'Main Entrance')
        timestamp = datetime.now()

        if not name:
            return jsonify({"error": "Name is required"}), 400

        print(f"[LOG] Attempting to log visitor: {name}")

        # FORCE CSV LOGGING (Reliability Fix)
        try:
            ensure_csv_file()
            with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([timestamp.strftime("%Y-%m-%d %H:%M:%S"), name, address, mobile, entry_point])
            print(f"[LOG] Visitor '{name}' saved to CSV successfully.")
        except Exception as csv_err:
            print(f"[ERROR] CSV Write Failed: {csv_err}")
            return jsonify({"status": "error", "message": f"CSV Error: {str(csv_err)}"}), 500
        
        # Optional: Try DB in background or ignore
        # (DB code removed to prevent 'Except' block confusion for now)
        
        return jsonify({"status": "success", "message": "Visitor logged"}), 201
    except Exception as e:
        print(f"[LOG] CRITICAL FAILURE: {e}")
        return jsonify({"status": "error", "message": f"Critical Error: {str(e)}"}), 500

if __name__ == '__main__':
    # Bootstrap logic on script start
    print("[SYSTEM] Bootstrapping College Navigation System...")
    ensure_visitor_table()
    engine.load_graph()
    app.run(host='0.0.0.0', port=5001)
