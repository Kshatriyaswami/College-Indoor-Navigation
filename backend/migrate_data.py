
import json
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "snjb_navigation")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )

def migrate():
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # Clean slate
        cur.execute("DELETE FROM edges")
        cur.execute("DELETE FROM nodes")

        # 1. Load Infrastructure Nodes
        with open('../src/data/nodes.json', 'r') as f:
            nodes_data = json.load(f)
            for n in nodes_data['nodes']:
                cur.execute("""
                    INSERT INTO nodes (id, name, floor, type, svg_id, department)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (n['id'], n['name'], n['floor'], n['type'], n['svg_id'], n.get('department', 'common')))

        # 2. Add Room Nodes
        with open('../src/data/rooms.json', 'r') as f:
            r_data = json.load(f)
            rooms = r_data['rooms']
            for r in rooms:
                cur.execute("""
                    INSERT INTO nodes (id, name, floor, type, svg_id, department)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO NOTHING
                """, (r['id'], r['name'], r['floor'], r['type'], r['svg_id'], r['department_id']))

        # 3. Load Edges from edges.json
        with open('../src/data/edges.json', 'r') as f:
            e_data = json.load(f)
            edges = e_data['edges']
            for e in edges:
                u, v, w = e['from'], e['to'], e.get('weight', 1.0)
                # Insert Bidirectional
                cur.execute("""
                    INSERT INTO edges (from_node, to_node, weight)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (from_node, to_node) DO UPDATE SET weight = EXCLUDED.weight
                """, (u, v, w))
                cur.execute("""
                    INSERT INTO edges (from_node, to_node, weight)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (from_node, to_node) DO UPDATE SET weight = EXCLUDED.weight
                """, (v, u, w))

        conn.commit()
        cur.close()
        conn.close()
        print(f"MIGRATION SUCCESS: DB updated from JSON sources.")

    except Exception as e:
        print(f"MIGRATION FAILED: {e}")

if __name__ == "__main__":
    migrate()
