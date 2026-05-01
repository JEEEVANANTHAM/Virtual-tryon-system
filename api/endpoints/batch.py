import asyncio
from typing import List
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pathlib import Path

from api.config import PERSON_DIR, CLOTH_DIR, VALID_OCCASIONS
from api.dependencies import pipeline_dependency
from api.job_store import job_store

router = APIRouter()

class BatchRequest(BaseModel):
    person_image_name: str
    cloth_names:       List[str] = Field(min_length=1, max_length=10)
    occasion:          str = 'casual'

async def run_batch_task(job_id: str, person_path: Path, cloth_paths: List[Path], occasion: str):
    try:
        results = []
        loop = asyncio.get_event_loop()
        pipeline = pipeline_dependency()

        for i, cloth_path in enumerate(cloth_paths):
            progress = int((i / len(cloth_paths)) * 90)
            await job_store.update(job_id, progress, f'Processing {cloth_path.name}')
            
            result = await loop.run_in_executor(
                None,
                lambda p=cloth_path: pipeline.run(person_path, p, occasion=occasion)
            )
            
            if result.get("success"):
                out_file = Path(result["output_path"]).name
                results.append({
                    "cloth": cloth_path.name,
                    "output_image_url": f"/static/output/{out_file}",
                    "suitability": result.get("suitability", {})
                })
            else:
                results.append({
                    "cloth": cloth_path.name,
                    "error": result.get("error", "Unknown pipeline error")
                })
                
        await job_store.complete(job_id, {"batch_results": results})
        
    except Exception as e:
        await job_store.fail(job_id, f"Batch Pipeline crashed: {str(e)}")


@router.post("/batch")
async def batch_endpoint(
    req: BatchRequest,
    background_tasks: BackgroundTasks
):
    if req.occasion not in VALID_OCCASIONS:
        raise HTTPException(status_code=400, detail=f"Invalid occasion. Must be one of {VALID_OCCASIONS}")
        
    person_path = PERSON_DIR / req.person_image_name
    if not person_path.exists():
        raise HTTPException(status_code=404, detail=f"Person image {req.person_image_name} not found in dataset.")

    cloth_paths = []
    for cloth_name in req.cloth_names:
        cp = CLOTH_DIR / cloth_name
        if not cp.exists():
            raise HTTPException(status_code=404, detail=f"Cloth image {cloth_name} not found in dataset.")
        cloth_paths.append(cp)

    # Create job
    job = await job_store.create("batch", {
        "person_image": req.person_image_name,
        "cloth_images": req.cloth_names,
        "occasion": req.occasion
    })
    
    # Launch background task
    background_tasks.add_task(run_batch_task, job.job_id, person_path, cloth_paths, req.occasion)

    return {
        "job_id": job.job_id,
        "status": "queued",
        "total_items": len(req.cloth_names),
        "poll_url": f"/api/v1/jobs/{job.job_id}"
    }
