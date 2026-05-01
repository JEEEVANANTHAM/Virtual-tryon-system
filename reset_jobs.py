import os
from pathlib import Path

# Delete the confusing memory file
db_file = Path("jobs_data.json")
if db_file.exists():
    os.remove(db_file)
    print("Old Job Memory Cleared.")
else:
    print("No memory file found to clear.")
