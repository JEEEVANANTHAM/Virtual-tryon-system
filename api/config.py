from pathlib import Path

PROJECT_ROOT   = Path(__file__).parent.parent
MODULES_DIR    = PROJECT_ROOT / 'modules'
UPLOAD_DIR     = PROJECT_ROOT / 'data' / 'api_uploads'
OUTPUT_DIR     = PROJECT_ROOT / 'data' / 'output'
PERSON_DIR     = PROJECT_ROOT / 'data' / 'person'
CLOTH_DIR      = PROJECT_ROOT / 'data' / 'cloth'

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE_MB   = 10
MAX_FILE_SIZE      = MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}

API_TITLE       = 'Virtual Try-On API'
API_VERSION     = '1.0.0'
API_DESCRIPTION = 'REST API for photorealistic virtual try-on with suitability analysis'
API_HOST        = '127.0.0.1'
API_PORT        = 8000

ALLOWED_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:8501',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:8501',
]

VALID_OCCASIONS      = ['interview', 'office', 'party', 'casual', 'outdoor']
RATE_LIMIT_TRYON     = '5/minute'
RATE_LIMIT_ANALYZE   = '20/minute'
RATE_LIMIT_DEFAULT   = '60/minute'
