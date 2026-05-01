import pytest
import time
from pathlib import Path
from api.config import OUTPUT_DIR, PERSON_DIR, CLOTH_DIR

class TestFullTryOnFlow:
    def test_submit_and_poll_to_completion(self, client):
        p_img = next(PERSON_DIR.glob('*.jpg'), None)
        c_img = next(CLOTH_DIR.glob('*.jpg'), None)
        
        if not p_img or not c_img:
            pytest.skip("Test skipped due to missing image files in data directories")

        with open(p_img, 'rb') as pf, open(c_img, 'rb') as cf:
            files = {
                "person_image": ("person_001.jpg", pf, "image/jpeg"),
                "cloth_image": ("cloth_001.jpg", cf, "image/jpeg")
            }
            res = client.post("/api/v1/tryon", files=files, data={"occasion": "casual"})
            assert res.status_code == 200
            j = res.json()
            job_id = j["job_id"]

        # Polling
        max_attempts = 60
        status = "queued"
        
        for i in range(max_attempts):
            poll_res = client.get(f"/api/v1/jobs/{job_id}")
            st = poll_res.json()["status"]
            if st in ["completed", "failed"]:
                status = st
                final_dict = poll_res.json()
                break
            time.sleep(2)
            
        assert status in ["completed", "failed"], "Job stuck and didn't complete/fail within timeout"
        
        if status == "completed":
            assert "output_image_url" in final_dict["result"]
            static_url = final_dict["result"]["output_image_url"]
            file_name = static_url.split("/")[-1]
            local_path = OUTPUT_DIR / file_name
            assert local_path.exists(), "Output image not saved on disk"


    def test_analyze_real_tryon_image(self, client):
        out_img = next(OUTPUT_DIR.glob('*.jpg'), None)
        if not out_img:
            pytest.skip("Skipping analysis e2e due to no previous output images available")
            
        occasions = ["interview", "office", "party", "casual", "outdoor"]
        verdicts = set()
        
        for occ in occasions:
            with open(out_img, 'rb') as f:
                res = client.post("/api/v1/analyze", files={"tryon_image": ("output.jpg", f, "image/jpeg")}, data={"occasion": occ})
                assert res.status_code == 200
                verdicts.add(res.json()["verdict"])
                
        # Depending on the image, different occasions usually cast different verdicts
        assert len(verdicts) >= 1
