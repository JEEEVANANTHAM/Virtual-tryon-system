import subprocess
import time
import os
import sys

def kill_port(port):
    try:
        output = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
        for line in output.strip().split('\n'):
            if 'LISTENING' in line:
                pid = line.strip().split()[-1]
                print(f"[RESET] Killing zombie on Port {port} (PID {pid})...")
                subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
    except:
        pass

if __name__ == "__main__":
    print("=== STARTING VIRTUAL TRY-ON SYSTEM ===")
    
    # 1. Total Reset
    kill_port(8000)
    kill_port(8502)
    
    # 2. Launch API
    print("[1/2] Launching API on Port 8000...")
    api_proc = subprocess.Popen([sys.executable, "run_api.py"], creationflags=subprocess.CREATE_NEW_CONSOLE)
    time.sleep(3) # Wait for port binding
    
    # 3. Launch Frontend
    print("[2/2] Launching Frontend on Port 8502...")
    fe_proc = subprocess.Popen([sys.executable, "run_frontend.py"], creationflags=subprocess.CREATE_NEW_CONSOLE)
    
    print("\n[SUCCESS] Both components are starting in new windows.")
    print("Wait 10 seconds, then open: http://localhost:8502")
    print("======================================")
