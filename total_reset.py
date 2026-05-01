import subprocess
import os

def kill_port(port):
    print(f"[RECOVERY] Searching for zombies on Port {port}...")
    try:
        # Finding the PID of the process on port
        output = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
        for line in output.strip().split('\n'):
            if 'LISTENING' in line:
                pid = line.strip().split()[-1]
                print(f"[KILL] Vaporizing PID {pid} on Port {port}...")
                subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
        return True
    except:
        return False

if __name__ == "__main__":
    print("=== TOTAL SYSTEM RESET ===")
    kill_port(8000)
    kill_port(8501)
    print("=== WORKSPACE CLEANED ===")
    print("Now run: python run_api.py")
