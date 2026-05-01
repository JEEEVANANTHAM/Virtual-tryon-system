import json
import shutil
from datetime import datetime
from pathlib import Path

# Fix path to match project structure
BASE_DIR = Path(__file__).parent.parent
HISTORY_DIR = BASE_DIR / "data" / "history"
IMAGES_DIR = HISTORY_DIR / "images"
METADATA_FILE = HISTORY_DIR / "history.json"

class HistoryManager:
    def __init__(self):
        # Ensure directories exist
        HISTORY_DIR.mkdir(parents=True, exist_ok=True)
        IMAGES_DIR.mkdir(parents=True, exist_ok=True)
        
        if not METADATA_FILE.exists():
            with open(METADATA_FILE, 'w') as f:
                json.dump([], f)

    def record_session(self, job_id, person_path, cloth_path, output_path, suitability, occasion, person_filename=None, cloth_filename=None):
        """
        Record a successful try-on session to permanent history.
        Copies images to history folder for persistence.
        """
        now = datetime.now()
        timestamp = now.isoformat()
        date_str = now.strftime("%d-%m-%Y")
        time_str = now.strftime("%H:%M")
        
        # 1. Define permanent paths
        p_path = Path(person_path)
        c_path = Path(cloth_path)
        o_path = Path(output_path)
        
        h_person = IMAGES_DIR / f"{job_id}_person{p_path.suffix}"
        h_cloth = IMAGES_DIR / f"{job_id}_cloth{c_path.suffix}"
        h_output = IMAGES_DIR / f"{job_id}_result{o_path.suffix}"
        
        # 2. Copy files to permanent vault
        try:
            shutil.copy2(p_path, h_person)
            shutil.copy2(c_path, h_cloth)
            shutil.copy2(o_path, h_output)
        except Exception as e:
            print(f"Error copying to history vault: {e}")
            return False

        # 3. Create entry
        score = suitability.get('occasion_score', 0)
        entry = {
            "job_id": job_id,
            "timestamp": timestamp,
            "date": date_str,
            "time": time_str,
            "occasion": occasion,
            "person_filename": person_filename or p_path.name,
            "cloth_filename": cloth_filename or c_path.name,
            "person_img": f"/static/history/images/{h_person.name}",
            "cloth_img": f"/static/history/images/{h_cloth.name}",
            "result_img": f"/static/history/images/{h_output.name}",
            "fit_score": round(score, 1),
            "suitability": suitability
        }

        # 4. Save to JSON
        try:
            data = []
            with open(METADATA_FILE, 'r') as f:
                data = json.load(f)
            
            data.insert(0, entry) # Most recent first
            
            with open(METADATA_FILE, 'w') as f:
                json.dump(data, f, indent=4)
            return True
        except Exception as e:
            print(f"Error writing to history.json: {e}")
            return False

    def get_history(self, limit=50):
        try:
            with open(METADATA_FILE, 'r') as f:
                return json.load(f)[:limit]
        except:
            return []

# Singleton instance
history_manager = HistoryManager()
