import sys
import os
from pathlib import Path

# Fix paths for local package imports so tests can see the 'api' folder
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
import io
from PIL import Image
from fastapi.testclient import TestClient
from api.main import app
from api.config import PERSON_DIR, CLOTH_DIR

@pytest.fixture(scope='session')
def client():
    # Only boots up the Heavy `get_pipeline()` cache once for the entire run
    with TestClient(app) as c:
        yield c

@pytest.fixture
def sample_person_image():
    images = list(PERSON_DIR.glob('*.jpg')) + list(PERSON_DIR.glob('*.png')) if PERSON_DIR else []
    if not images:
        pytest.skip("No person images found to test")
    return str(images[0])

@pytest.fixture
def sample_cloth_image():
    images = list(CLOTH_DIR.glob('*.jpg')) + list(CLOTH_DIR.glob('*.png')) if CLOTH_DIR else []
    if not images:
        pytest.skip("No cloth images found to test")
    return str(images[0])

@pytest.fixture
def fake_image_bytes():
    img = Image.new('RGB', (64, 64), color=(200, 150, 100))
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG')
    return buffer.getvalue()
