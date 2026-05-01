from fastapi import APIRouter, HTTPException
from api.job_store import job_store, Job
from typing import List

router = APIRouter()

@router.get("/jobs/{job_id}", response_model=Job)
async def get_job_status(job_id: str):
    # Strip quotes if the user accidentally copy-pasted them
    clean_id = job_id.strip('"').strip("'")
    job = await job_store.get_status(clean_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {clean_id} not found.")
    return job

@router.get("/jobs")
async def list_jobs():
    jobs = await job_store.list_jobs()
    return {"jobs": [j.to_dict() for j in jobs]}

@router.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    clean_id = job_id.strip('"').strip("'")
    # Actually we don't need deletion for testing, but let's keep it robust
    job = await job_store.get_status(clean_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    # Delete logic from dict:
    del job_store._jobs[clean_id]
    return {"message": f"Job {clean_id} deleted."}
