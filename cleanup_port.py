import os
import subprocess
import sys

def kill_port(port):
    print(f"Searching for processes on port {port}...")
    try:
        # Use netstat to find PID
        cmd = f"netstat -ano | findstr :{port}"
        output = subprocess.check_output(cmd, shell=True).decode()
        
        pids = set()
        for line in output.strip().split('\n'):
            parts = line.split()
            if len(parts) >= 5:
                # The PID is the last element in the row
                pids.add(parts[-1])
        
        if not pids:
            print(f"No processes found on port {port}.")
            return

        for pid in pids:
            print(f"Found PID {pid}. Terminating...")
            os.system(f"taskkill /F /PID {pid}")
            print(f"PID {pid} terminated successfully.")
            
    except Exception as e:
        print(f"Error while cleaning port: {e}")

if __name__ == "__main__":
    kill_port(8000)
