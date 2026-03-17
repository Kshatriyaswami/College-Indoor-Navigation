import json
import time
import networkx as nx
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "snjb_navigation")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "your_password_here")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

class NavigationTester:
    def __init__(self):
        self.graph = nx.Graph()
        self.nodes = []
        self.errors = []

    def load_graph(self):
        try:
            # Attempt DB Connection
            print("[INFO] Attempting to connect to PostgreSQL...")
            conn = get_db_connection()

            cur = conn.cursor()
            cur.execute("SELECT id, name, floor, svg_id FROM nodes")
            rows = cur.fetchall()
            for row in rows:
                self.nodes.append(row[0])
                self.graph.add_node(row[0], data=row)
            
            cur.execute("SELECT from_node, to_node, weight FROM edges")
            edges = cur.fetchall()
            for edge in edges:
                self.graph.add_edge(edge[0], edge[1], weight=edge[2])
            
            cur.close()
            conn.close()
            print("[INFO] Graph loaded from PostgreSQL.")
            return True
        except Exception as e:
            print(f"[WARN] DB Connection Failed: {e}. Falling back to JSON mapping for logic testing.")
            try:
                # JSON Fallback for testing logic in environments without Postgres
                base_path = os.path.dirname(os.path.abspath(__file__))
                nodes_path = os.path.join(base_path, "..", "src", "data", "nodes.json")
                with open(nodes_path, 'r') as f:
                    data = json.load(f)
                    for node in data['nodes']:
                        self.nodes.append(node['id'])
                        self.graph.add_node(node['id'], data=node)

                
                # Mock edges based on standard connections for the test
                # This ensures the tests can verify Dijkstra's logic
                mock_edges = [
                    ("node-g-ent-main", "node-g-cor-main", 1.0),
                    ("node-g-cor-main", "principal-office", 1.0),
                    ("node-g-cor-main", "node-g-junc-main", 1.0),
                    ("node-g-junc-main", "node-g-stair", 2.0),
                    ("node-g-junc-main", "node-g-lift", 1.0),
                    ("node-g-stair", "node-f1-stair", 2.0),
                    ("node-g-lift", "node-f1-lift", 1.0),
                    ("node-f1-stair", "node-f1-cor-main", 1.0),
                    ("node-f1-lift", "node-f1-cor-main", 1.0),
                    ("node-f1-cor-main", "hod-comp", 1.0),
                    ("node-f1-cor-main", "lab-f1", 1.0),
                    ("node-f1-stair", "node-f2-stair", 2.0),
                    ("node-f2-stair", "node-f2-cor-main", 1.0),
                    ("node-f2-cor-main", "auditorium-dest", 1.0)
                ]
                for u, v, w in mock_edges:
                    self.graph.add_edge(u, v, weight=w)
                print("[INFO] Graph loaded from JSON/Mocks.")
                return True
            except Exception as ex:
                print(f"[ERROR] JSON Fallback Failed: {ex}")
                return False


    def test_routing_performance(self):
        print("\n--- 1. ROUTING PERFORMANCE TESTING ---")
        test_cases = [
            ("node-g-ent-main", "principal-office", "Short (Same Floor)"),
            ("node-g-ent-main", "hod-comp", "Medium (Floor Change)"),
            ("node-g-ent-main", "auditorium-dest", "Long (Multi-Floor)"),
            ("principal-office", "lab-f1", "Cross-Department")
        ]

        for start, end, label in test_cases:
            start_time = time.time()
            try:
                path = nx.shortest_path(self.graph, source=start, target=end, weight='weight')
                duration = (time.time() - start_time) * 1000
                print(f"[PASS] {label}: {len(path)} nodes, {duration:.2f}ms")
            except Exception as e:
                print(f"[FAIL] {label}: {e}")
                self.errors.append(f"Unreachable: {start} to {end}")

    def test_weight_preference(self):
        print("\n--- 2. WEIGHT PREFERENCE TESTING (LIFT VS STAIRS) ---")
        # Route from Ground to First
        try:
            path = nx.shortest_path(self.graph, source="node-g-junc-main", target="node-f1-cor-main", weight='weight')
            has_lift = any("lift" in node for node in path)
            has_stair = any("stair" in node for node in path)
            
            if has_lift and not has_stair:
                print("[PASS] System correctly prefers Lift (Weight 1.0) over Stairs (Weight 2.0)")
            elif has_stair:
                print("[WARN] System used Stairs when Lift was available (Weighting issue?)")
            else:
                print("[INFO] Path used unique connection.")
        except Exception as e:
            print(f"[FAIL] Weight test: {e}")

    def test_data_consistency(self):
        print("\n--- 3. DATA CONSISTENCY TESTING ---")
        # 1. Check for orphan nodes (no connections)
        orphans = [(n, self.graph.nodes[n].get('data', {}).get('name', 'Unknown')) 
                   for n in self.nodes if self.graph.has_node(n) and self.graph.degree(n) == 0]
        if orphans:
            print(f"[FAIL] Found {len(orphans)} orphan nodes:")
            for oid, name in orphans:
                print(f"  - {oid} ({name})")
        else:
            print("[PASS] All nodes are connected to the graph.")


        # 2. Check for missing SVG Mappings in loaded data
        missing_svg = []
        for n_id in self.nodes:
            node_data = self.graph.nodes[n_id].get('data', {})
            # Handle both row (DB) and dict (JSON) access patterns
            svg_id = node_data[3] if isinstance(node_data, tuple) else node_data.get('svg_id')
            if not svg_id:
                missing_svg.append(n_id)
        
        if missing_svg:
            print(f"[FAIL] Missing SVG IDs for: {missing_svg}")
        else:
            print("[PASS] All nodes have valid SVG mappings.")


    def test_faculty_resolution(self):
        print("\n--- 4. FACULTY RESOLUTION TESTING ---")
        base_path = os.path.dirname(os.path.abspath(__file__))
        faculty_path = os.path.join(base_path, "..", "src", "data", "faculty.json")
        with open(faculty_path, 'r') as f:
            data = json.load(f)
            faculty = data['faculty']

        
        missing_locations = []
        for f in faculty:
            if f['location_id'] not in self.nodes:
                missing_locations.append(f"{f['name']} -> {f['location_id']}")
        
        if missing_locations:
            print(f"[FAIL] {len(missing_locations)} faculty members mapped to missing nodes: {missing_locations}")
        else:
            print("[PASS] All faculty members resolve to valid nodes.")

if __name__ == "__main__":
    tester = NavigationTester()
    results = {
        "routing": [],
        "weights": "FAIL",
        "consistency": "FAIL",
        "faculty": "FAIL",
        "errors": tester.errors
    }
    
    # Simple result collection for the summary
    if tester.load_graph():
        tester.test_routing_performance()
        tester.test_weight_preference()
        tester.test_data_consistency()
        tester.test_faculty_resolution()

        # Performance summary for JSON
        for start, end, label in [
            ("node-g-ent-main", "principal-office", "Short"),
            ("node-g-ent-main", "hod-comp", "Medium"),
            ("node-g-ent-main", "auditorium-dest", "Long")
        ]:
            s = time.time()
            try:
                p = nx.shortest_path(tester.graph, source=start, target=end, weight='weight')
                results["routing"].append({"case": label, "nodes": len(p), "time_ms": (time.time()-s)*1000})
            except: pass
        
        # Weights
        try:
            p = nx.shortest_path(tester.graph, source="node-g-junc-main", target="node-f1-cor-main", weight='weight')
            results["weights"] = "PASS" if any("lift" in n for n in p) else "WARN"
        except: pass
        
        # Consistency
        orphans = [n for n in tester.nodes if tester.graph.has_node(n) and tester.graph.degree(n) == 0]
        results["consistency"] = "PASS" if not orphans else f"FAIL: {len(orphans)} orphans"
        
        # Save results
        with open('test_results.json', 'w') as f:
            json.dump(results, f, indent=2)
        print("\n[SUCCESS] Results saved to test_results.json")
    else:
        print("Skipping tests due to DB connection failure.")


