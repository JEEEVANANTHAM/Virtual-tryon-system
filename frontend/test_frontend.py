import sys
from pathlib import Path
from PIL import Image
import io

# Ensure root is in path
root = Path(__file__).parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from frontend.config import OCCASIONS, VERDICT_COLORS, ALLOWED_TYPES
from frontend.styles import verdict_card_html, feature_tags_html
from frontend.views.upload import validate_upload

class FakeFile:
    def __init__(self, name: str, data: bytes):
        self.name = name
        self._data = data
    def getvalue(self):
        return self._data
    def read(self):
        return self._data
    def seek(self, pos):
        pass

def test_config_consistency():
    assert len(OCCASIONS) == 5
    assert len(VERDICT_COLORS) == 3
    assert 'jpg' in ALLOWED_TYPES
    print("PASS: Config Test")

def test_verdict_card_generation():
    suitable_html = verdict_card_html('SUITABLE', 95.0, 'Perfect fit')
    assert 'SUITABLE' in suitable_html
    assert '95%' in suitable_html
    
    avoid_html = verdict_card_html('AVOID', 10.0, 'Does not match')
    assert 'AVOID' in avoid_html
    assert '10%' in avoid_html
    print("PASS: Verdict Cards")

def test_feature_tags_styling():
    feats = {'color_dominance': 'bright', 'texture_density': 'high'}
    html = feature_tags_html(feats)
    assert 'bright' in html
    assert 'feature-tag' in html
    print("PASS: Feature Tags")

# ── Validation Tests ─────────────────────────────────────────────
def test_upload_validation_valid():
    img = Image.new('RGB', (100, 100), color='white')
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    fake = FakeFile('test.jpg', buf.getvalue())
    valid, err = validate_upload(fake)
    assert valid is True
    assert err == ''
    print("PASS: Valid Upload")

def test_upload_validation_invalid_type():
    fake = FakeFile('test.pdf', b'fake data')
    valid, err = validate_upload(fake)
    assert valid is False
    assert 'File type pdf not allowed' in err
    print("PASS: Type Check")

def test_upload_validation_too_large():
    # 11MB file
    fake = FakeFile('large.jpg', b'0' * (11*1024*1024))
    valid, err = validate_upload(fake)
    assert valid is False
    assert 'File too large' in err
    print("PASS: Size Check")

if __name__ == '__main__':
    print("Starting Frontend Module Tests...")
    try:
        test_config_consistency()
        test_verdict_card_generation()
        test_feature_tags_styling()
        test_upload_validation_valid()
        test_upload_validation_invalid_type()
        test_upload_validation_too_large()
        print("ALL CRITICAL FRONTEND TESTS PASSED!")
    except Exception as e:
        print(f"TEST FAILED: {e}")
        sys.exit(1)
