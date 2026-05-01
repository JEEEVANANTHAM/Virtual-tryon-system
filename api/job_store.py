import asyncio
import uuid
import json
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from pathlib import Path

class JobStatus(str, Enum):
    QUEUED    = 'queued'
    RUNNING   = 'running'
    COMPLETED = 'completed'
    FAILED    = 'failed'

class Job(BaseModel):
    job_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    type: str
    status: JobStatus = JobStatus.QUEUED
    metadata: dict = {}
    progress: int = 0
    stage: str = "Initializing"
    result: Optional[dict] = None
    error: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None

    def update(self, progress: int, stage: str):
        self.progress = progress
        self.stage = stage

    def set_completed(self, result_dict: dict):
        self.status = JobStatus.COMPLETED
        self.result = result_dict
        self.completed_at = datetime.now().isoformat()
        self.progress = 100

    def set_failed(self, error_msg: str):
        self.status = JobStatus.FAILED
        self.error = error_msg
        self.completed_at = datetime.now().isoformat()

    def to_dict(self):
        d = self.dict()
        d['status'] = self.status.value
        return d

class JobStore:
    def __init__(self, persistence_file: str = "jobs_data.json"):
        self._jobs: Dict[str, Job] = {}
        self._lock = asyncio.Lock()
        self._file = Path(persistence_file)
        self._load()

    def _load(self):
        if self._file.exists():
            try:
                with open(self._file, 'r') as f:
                    data = json.load(f)
                    for jid, jdata in data.items():
                        try:
                            # Clean up old field names if they exist
                            if 'job_type' in jdata: jdata['type'] = jdata.pop('job_type')
                            if 'params' in jdata: jdata['metadata'] = jdata.pop('params')
                            
                            if 'status' in jdata:
                                jdata['status'] = JobStatus(jdata['status'])
                            self._jobs[jid] = Job(**jdata)
                        except:
                            print(f"[API DEBUG] Skipping incompatible old job {jid}")
                            continue
            except Exception as e:
                print(f"Error loading jobs: {e}")

    def _save(self):
        try:
            with open(self._file, 'w') as f:
                serializable = {jid: j.to_dict() for jid, j in self._jobs.items()}
                json.dump(serializable, f, indent=4)
        except Exception as e:
            print(f"Error saving jobs: {e}")

    async def create(self, type: str, metadata: dict) -> Job:
        async with self._lock:
            job = Job(type=type, metadata=metadata)
            self._jobs[job.job_id] = job
            self._save()
            return job

    async def get_status(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    async def update(self, job_id: str, progress: int, stage: str):
        async with self._lock:
            job = self._jobs.get(job_id)
            if job:
                job.update(progress, stage)
                self._save()

    async def complete(self, job_id: str, result_dict: dict):
        async with self._lock:
            job = self._jobs.get(job_id)
            if job:
                job.set_completed(result_dict)
                self._save()

    async def fail(self, job_id: str, error_msg: str):
        async with self._lock:
            job = self._jobs.get(job_id)
            if job:
                job.set_failed(error_msg)
                self._save()

    async def list_jobs(self) -> List[Job]:
        return list(self._jobs.values())

job_store = JobStore()
