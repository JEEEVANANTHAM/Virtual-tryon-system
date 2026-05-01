import httpx
import time
import streamlit as st
from typing import Dict, List, Optional, Any
from frontend.config import API_BASE_URL, API_V1_URL, API_TIMEOUT_SEC, POLL_INTERVAL_SEC, POLL_MAX_ATTEMPTS

class APIClient:
    def __init__(self):
        self.client = httpx.Client(timeout=API_TIMEOUT_SEC)

    def is_api_available(self) -> bool:
        try:
            response = self.client.get(f"{API_BASE_URL}/health", timeout=3)
            return response.status_code == 200
        except:
            return False

    def submit_tryon(self, person_bytes: bytes, person_name: str, cloth_bytes: bytes, cloth_name: str, occasion: str) -> dict:
        try:
            files = {
                'person_image': (person_name, person_bytes, 'image/jpeg'),
                'cloth_image': (cloth_name, cloth_bytes, 'image/jpeg'),
            }
            data = {'occasion': occasion}
            response = self.client.post(f"{API_V1_URL}/tryon", files=files, data=data)
            response.raise_for_status()
            return {'success': True, 'data': response.json()}
        except httpx.HTTPStatusError as e:
            return {'success': False, 'error': f"API error {e.response.status_code}: {e.response.text}"}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def get_job_status(self, job_id: str) -> dict:
        try:
            response = self.client.get(f"{API_V1_URL}/jobs/{job_id}")
            response.raise_for_status()
            return {'success': True, 'data': response.json()}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def poll_until_complete(self, job_id: str, progress_bar=None, status_text=None) -> dict:
        for i in range(POLL_MAX_ATTEMPTS):
            res = self.get_job_status(job_id)
            if not res['success']:
                return res
            
            job = res['data']
            status = job.get('status')
            progress = job.get('progress', 0)
            stage = job.get('stage', 'Processing')
            
            if progress_bar:
                progress_bar.progress(progress / 100)
            if status_text:
                status_text.text(f'⏳ {stage} ({progress}%)')
            
            if status == 'completed':
                return {'success': True, 'data': job}
            if status == 'failed':
                return {'success': False, 'error': job.get('error', 'Job failed')}
                
            time.sleep(POLL_INTERVAL_SEC)
            
        return {'success': False, 'error': f'Timeout after {POLL_MAX_ATTEMPTS * POLL_INTERVAL_SEC}s'}

    def analyze_image(self, image_bytes: bytes, image_name: str, occasion: str) -> dict:
        try:
            files = {'tryon_image': (image_name, image_bytes, 'image/jpeg')}
            data = {'occasion': occasion}
            # Analysis takes longer
            response = self.client.post(f"{API_V1_URL}/analyze", files=files, data=data, timeout=30)
            response.raise_for_status()
            return {'success': True, 'data': response.json()}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def submit_batch(self, person_name: str, cloth_names: List[str], occasion: str) -> dict:
        try:
            payload = {
                'person_image_name': person_name,
                'cloth_names': cloth_names,
                'occasion': occasion
            }
            response = self.client.post(f"{API_V1_URL}/batch", json=payload)
            response.raise_for_status()
            return {'success': True, 'data': response.json()}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def fetch_image(self, image_url: str) -> Optional[bytes]:
        try:
            # images are at root /static/
            full_url = f"{API_BASE_URL}{image_url}"
            response = self.client.get(full_url)
            response.raise_for_status()
            return response.content
        except:
            return None

    def get_history(self, limit: int = 50) -> dict:
        try:
            response = self.client.get(f"{API_V1_URL}/history?limit={limit}")
            response.raise_for_status()
            return {'success': True, 'data': response.json()}
        except Exception as e:
            return {'success': False, 'error': str(e)}

@st.cache_resource
def get_api_client() -> APIClient:
    return APIClient()
