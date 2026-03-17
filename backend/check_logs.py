import os
import psycopg2
import csv
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "snjb_navigation")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

# Path to CSV fallback
CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visitor_logs.csv")

def check_db_logs():
    print(f"\n[SOURCE: DATABASE via PostgreSQL]")
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASS
        )
        cur = conn.cursor()
        
        cur.execute("SELECT to_regclass('public.visitor_logs');")
        if not cur.fetchone()[0]:
            print("  [STATUS] Table 'visitor_logs' not found (DB might is unused).")
            return

        cur.execute("SELECT id, visitor_name, visitor_mobile, entry_point, entry_time FROM visitor_logs ORDER BY id DESC LIMIT 5")
        rows = cur.fetchall()
        
        if not rows:
            print("  [STATUS] Connected, but table is empty.")
        else:
            print("-" * 100)
            print(f"{'ID':<5} | {'Name':<20} | {'Mobile':<15} | {'Entry Point':<20} | {'Time'}")
            print("-" * 100)
            for row in rows:
                rid, name, mobile, entry, time = row
                time_str = time.strftime("%Y-%m-%d %H:%M:%S") if time else "N/A"
                print(f"{rid:<5} | {name[:20]:<20} | {mobile[:15]:<15} | {entry[:20]:<20} | {time_str}")
            print("-" * 100)
            
        cur.close()
        conn.close()

    except Exception:
        print("  [STATUS] Could not connect to Database (Check credentials/service).")

def check_csv_logs():
    print(f"\n[SOURCE: CSV FALLBACK ({CSV_FILE})]")
    if not os.path.exists(CSV_FILE):
        print("  [STATUS] File not found. No local logs yet.")
        return

    try:
        with open(CSV_FILE, mode='r', encoding='utf-8') as f:
            reader = list(csv.reader(f))
            if len(reader) <= 1: # Only header or empty
                print("  [STATUS] File exists but contains no data entries.")
                return

            print("-" * 100)
            # Print Header
            header = reader[0]
            print(f"{header[0]:<20} | {header[1]:<20} | {header[3]:<15} | {header[4]:<20}")
            print("-" * 100)

            # Print last 5 rows (reversed)
            data_rows = reader[1:]
            for row in reversed(data_rows[-5:]):
                # Ensure row has enough columns
                if len(row) >= 5:
                     print(f"{row[0]:<20} | {row[1]:<20} | {row[3]:<15} | {row[4]:<20}")
            print("-" * 100)
            
    except Exception as e:
        print(f"  [ERROR] Could not read CSV: {e}")

if __name__ == "__main__":
    print("="*60)
    print(" VISITOR LOG CHECKER TOOL")
    print("="*60)
    
    # Check both sources to be sure
    check_db_logs()
    check_csv_logs()
    
    print("\n[DONE]")
