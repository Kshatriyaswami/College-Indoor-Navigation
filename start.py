import subprocess
import time
import os
import sys
import threading
from queue import Queue, Empty
import urllib.request

def enqueue_output(out, queue, prefix):
    try:
        for line in iter(out.readline, ''):
            if line:
                queue.put(f"{prefix}: {line.strip()}")
    except Exception:
        pass
    finally:
        out.close()

def start_services():
    print("="*60)
    print("      SNJB COLLEGE INDOOR NAVIGATION SYSTEM STARTUP")
    print("="*60)

    # 1. Start Both Services in Parallel
    print("\n[INFO] Launching Background Services...")
    
    # Backend (Python)
    backend_proc = subprocess.Popen(
        [sys.executable, "backend/app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=os.environ.copy()
    )

    # Frontend (Vite)
    frontend_proc = subprocess.Popen(
        ["npm", "run", "dev"],
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=os.environ.copy()
    )

    # Queue for asynchronous output
    q = Queue()
    t_be = threading.Thread(target=enqueue_output, args=(backend_proc.stdout, q, "BACKEND"))
    t_fe = threading.Thread(target=enqueue_output, args=(frontend_proc.stdout, q, "FRONTEND"))
    t_be.daemon = True
    t_fe.daemon = True
    t_be.start()
    t_fe.start()

    print("[INFO] Services initiated. Press Ctrl+C to stop.\n")
    
    backend_ready = False
    frontend_ready = False
    start_time = time.time()

    try:
        # Wait phase (Up to 30 seconds to detect "Ready")
        while time.time() - start_time < 30:
            # Poll both procs to see if they died early
            if backend_proc.poll() is not None:
                print(f"[ERROR] Backend exited with code {backend_proc.returncode}")
                break
            if frontend_proc.poll() is not None:
                print(f"[ERROR] Frontend exited with code {frontend_proc.returncode}")
                break

            # Check Health API
            if not backend_ready:
                try:
                    with urllib.request.urlopen("http://localhost:5001/api/health", timeout=1) as r:
                        if r.status == 200:
                            backend_ready = True
                            print("      [CHECK] Backend API is ONLINE")
                except:
                    pass

            # Check for output lines
            try:
                while True:
                    line = q.get_nowait()
                    if not backend_ready and ("READY" in line or "Fallback" in line or "Running on" in line):
                        backend_ready = True
                    if not frontend_ready and ("Local:" in line or "8080" in line):
                        frontend_ready = True
                    
                    # Print important lines
                    if any(x in line for x in ["ERROR", "Exception", "Local", "Network", "READY"]):
                        print(f"      {line}")
            except Empty:
                pass

            if backend_ready and frontend_ready:
                print("\n" + "="*60)
                print(" [READY] SNJB Navigation System is online.")
                print(" [URL]   http://localhost:8080")
                print("="*60)
                break
            
            time.sleep(1)

        # Run phase (Keep alive)
        while True:
            if backend_proc.poll() is not None:
                print("[ALERT] Backend stopped.")
                break
            if frontend_proc.poll() is not None:
                print("[ALERT] Frontend stopped.")
                break
            
            # Drain queue to prevent memory leak
            try:
                while True:
                    line = q.get_nowait()
                    if "Exception" in line or "CRITICAL" in line:
                        print(f"      {line}")
            except Empty:
                pass
            
            time.sleep(2)

    except KeyboardInterrupt:
        print("\n[INFO] Shutting down services...")
    finally:
        # Graceful-ish kill
        backend_proc.terminate()
        frontend_proc.terminate()
        try:
            backend_proc.wait(timeout=2)
            frontend_proc.wait(timeout=2)
        except:
            backend_proc.kill()
            frontend_proc.kill()
        print("[DONE] Cleanup complete.")

if __name__ == "__main__":
    start_services()
