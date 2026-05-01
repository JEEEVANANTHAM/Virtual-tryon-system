import subprocess
import sys
from pathlib import Path

if __name__ == '__main__':
    print('Starting Streamlit Frontend...')
    print('URL: http://localhost:8502')
    print('Requirements: python run_api.py must be running.')
    
    # Project root is the current directory
    root = Path(__file__).parent
    
    # Add frontend to python path if needed (though Streamlit handles it well)
    # subprocess.run handles the streamlit call directly
    
    cmd = [
        sys.executable, '-m', 'streamlit', 'run',
        'frontend/app.py',
        '--server.port', '8502',
        '--server.address', '0.0.0.0',
        '--browser.gatherUsageStats', 'false'
    ]
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print('\nStopping Streamlit Frontend...')
    except Exception as e:
        print(f'Error starting frontend: {e}')
