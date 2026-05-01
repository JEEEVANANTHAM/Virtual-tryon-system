import uvicorn
import sys
import os
import subprocess
from pathlib import Path

# Fix paths for local package imports
sys.path.insert(0, str(Path(__file__).parent))

def cleanup_port():
    print("[CLEANUP] Checking for zombie processes on Port 8000...")
    try:
        # Finding the PID of the process on port 8000
        output = subprocess.check_output("netstat -ano | findstr :8000", shell=True).decode()
        for line in output.strip().split('\n'):
            if 'LISTENING' in line:
                pid = line.strip().split()[-1]
                print(f"[KILL] Found zombie process (PID {pid}). Vaporizing...")
                subprocess.run(f"taskkill /F /PID {pid}", shell=True, capture_output=True)
    except Exception:
        print("[CLEANUP] Port 8000 is clear.")

from api.main import app
from api.config import API_HOST, API_PORT

if __name__ == '__main__':
    cleanup_port()
    print('Starting Virtual Try-On API...')
    print(f'Swagger docs: http://{API_HOST}:8000/docs')
    print(f'Health check: http://{API_HOST}:8000/health')
    
    uvicorn.run(
        "api.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=False,
        workers=1,
        log_level='info'
    )
