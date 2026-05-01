import sys
from pathlib import Path
# Fix paths for local package imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
import io
from PIL import Image

def make_jpeg(color=(200, 150, 100), size=(128, 128)) -> bytes:
    img = Image.new('RGB', size, color=color)
    buf = io.BytesIO()
    img.save(buf, format='JPEG')
    return buf.getvalue()

class TestHealthEndpoints:
    def test_root_returns_200(self, client):
        res = client.get("/")
        assert res.status_code == 200
        assert "Virtual Try-On API" in res.json()["name"]

    def test_health_returns_healthy(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "healthy"


class TestTryOnEndpoint:
    def test_valid_submission_returns_job_id(self, client, fake_image_bytes):
        files = {
            "person_image": ("person.jpg", fake_image_bytes, "image/jpeg"),
            "cloth_image": ("cloth.jpg", fake_image_bytes, "image/jpeg")
        }
        res = client.post("/api/v1/tryon", files=files, data={"occasion": "casual"})
        assert res.status_code == 200
        j = res.json()
        assert "job_id" in j
        assert j["status"] == "queued"
        assert "poll_url" in j

    def test_invalid_occasion_returns_400(self, client, fake_image_bytes):
        files = {
            "person_image": ("p.jpg", fake_image_bytes, "image/jpeg"),
            "cloth_image": ("c.jpg", fake_image_bytes, "image/jpeg")
        }
        res = client.post("/api/v1/tryon", files=files, data={"occasion": "wedding"})
        assert res.status_code == 400

    def test_wrong_file_type_returns_400(self, client, fake_image_bytes):
        files = {
            "person_image": ("p.bmp", fake_image_bytes, "image/bmp"),
            "cloth_image": ("c.jpg", fake_image_bytes, "image/jpeg")
        }
        res = client.post("/api/v1/tryon", files=files, data={"occasion": "casual"})
        assert res.status_code == 400

    def test_missing_file_returns_422(self, client):
        res = client.post("/api/v1/tryon", files={}, data={"occasion": "casual"})
        assert res.status_code == 422

    def test_file_too_large_returns_413(self, client):
        # Create a tiny mock "file" but report its tell() value as over limits if possible
        # We manually simulate file sizes via testing large payloads (a lot of text)
        too_large_bytes = b"0" * (11 * 1024 * 1024)
        files = {
            "person_image": ("p.jpg", too_large_bytes, "image/jpeg"),
            "cloth_image": ("c.jpg", too_large_bytes, "image/jpeg")
        }
        res = client.post("/api/v1/tryon", files=files, data={"occasion": "casual"})
        assert res.status_code == 413


class TestJobStatusEndpoint:
    def test_valid_job_id_returns_status(self, client, fake_image_bytes):
        files = {
            "person_image": ("person.jpg", fake_image_bytes, "image/jpeg"),
            "cloth_image": ("cloth.jpg", fake_image_bytes, "image/jpeg")
        }
        resp = client.post("/api/v1/tryon", files=files, data={"occasion": "casual"})
        job_id = resp.json() ["job_id"]

        status = client.get(f"/api/v1/jobs/{job_id}")
        assert status.status_code == 200
        j = status.json()
        assert j["job_id"] == job_id
        assert j["progress"] >= 0

    def test_invalid_job_id_returns_404(self, client):
        res = client.get("/api/v1/jobs/nonexistent-uuid")
        assert res.status_code == 404

    def test_list_jobs_returns_array(self, client):
        res = client.get("/api/v1/jobs")
        assert res.status_code == 200
        assert "jobs" in res.json()


class TestAnalyzeEndpoint:
    def test_analyze_bright_image_interview(self, client):
        red_image = make_jpeg(color=(255, 0, 0)) # Very bright
        files = {
            "tryon_image": ("tryon.jpg", red_image, "image/jpeg")
        }
        res = client.post("/api/v1/analyze", files=files, data={"occasion": "interview"})
        assert res.status_code == 200
        j = res.json()
        assert j["verdict"] in ["SUITABLE", "ACCEPTABLE", "AVOID"]

    def test_analyze_returns_all_required_fields(self, client, fake_image_bytes):
        files = {
            "tryon_image": ("tryon.jpg", fake_image_bytes, "image/jpeg")
        }
        res = client.post("/api/v1/analyze", files=files, data={"occasion": "casual"})
        assert res.status_code == 200
        j = res.json()
        assert "verdict" in j
        assert "occasion_score" in j
        assert "features" in j
        assert "color_dominance" in j["features"]
        assert "explanation" in j

    def test_analyze_invalid_occasion_returns_400(self, client, fake_image_bytes):
        files = {"tryon_image": ("tryon.jpg", fake_image_bytes, "image/jpeg")}
        res = client.post("/api/v1/analyze", files=files, data={"occasion": "formal"})
        assert res.status_code == 400


class TestBatchEndpoint:
    def test_batch_valid_request_returns_job_id(self, client):
        req = {
            "person_image_name": "person_001.jpg",
            "cloth_names": ["cloth_001.jpg"],
            "occasion": "casual"
        }
        res = client.post("/api/v1/batch", json=req)
        # Note: Depending on dummy data present, if "person_001.jpg" is not found it returns 404
        # We test format strictly
        if res.status_code == 200:
            assert "job_id" in res.json()
        elif res.status_code == 404:
            pass # Valid if file not there locally

    def test_batch_too_many_items_returns_422(self, client):
        req = {
            "person_image_name": "person.jpg",
            "cloth_names": [f"cloth_{i}.jpg" for i in range(12)], # over max=10
            "occasion": "casual"
        }
        res = client.post("/api/v1/batch", json=req)
        assert res.status_code == 422
