import uuid
import asyncio
import aiofiles
from pathlib import Path
from fastapi import APIRouter, File, Form, UploadFile, BackgroundTasks, HTTPException

from api.config import UPLOAD_DIR, MAX_FILE_SIZE, ALLOWED_EXTENSIONS, VALID_OCCASIONS
from api.dependencies import pipeline_dependency
from api.job_store import job_store, JobStatus
import os

router = APIRouter()

async def run_pipeline_task(job_id: str, person_path: Path, cloth_path: Path, occasion: str, person_filename: str = None, cloth_filename: str = None):
    print(f"[API DEBUG] Background Task Started for Job {job_id}")
    try:
        await job_store.update(job_id, 10, 'Stage 1: Body Detection')
        print(f"[API DEBUG] Stage 1...")
        await job_store.update(job_id, 25, 'Stage 2: Segmentation')
        print(f"[API DEBUG] Stage 2...")
        await job_store.update(job_id, 40, 'Stage 3: Garment Analysis')
        print(f"[API DEBUG] Stage 3...")
        
        loop = asyncio.get_event_loop()
        print(f"[API DEBUG] Loading Pipeline...")
        pipeline = pipeline_dependency()
        
        print(f"[API DEBUG] Executing Pipeline.run()...")
        # Non-blocking executor for heavy ML workload
        result = await loop.run_in_executor(
            None,
            lambda: pipeline.run(person_path, cloth_path, occasion=occasion)
        )
        
        print(f"[API DEBUG] Pipeline finished. Success: {result.get('success')}")
        await job_store.update(job_id, 95, 'Stage 7: Suitability Analysis')
        
        if result.get("success"):
            out_file = Path(result["output_path"]).name
            final_res = {
                "output_image_url": f"/static/output/{out_file}",
                "suitability": result.get("suitability", {})
            }
            # Record to permanent history vault
            from api.history_manager import history_manager
            history_manager.record_session(
                job_id, person_path, cloth_path, result["output_path"], 
                result.get("suitability", {}), occasion,
                person_filename=person_filename, cloth_filename=cloth_filename
            )
            await job_store.complete(job_id, final_res)
            print(f"[API DEBUG] Job {job_id} COMPLETED and ARCHIVED.")
        else:
            err = result.get("error", "Unknown pipeline error")
            print(f"[API DEBUG] Pipeline Error: {err}")
            await job_store.fail(job_id, err)
            
    except Exception as e:
        print(f"[API DEBUG] CRITICAL TASK ERROR: {e}")
        await job_store.fail(job_id, f"Pipeline crashed: {str(e)}")
    finally:
        # Cleanup temp upload files
        pass # Optional cleanup

@router.post("/tryon")
async def tryon_endpoint(
    background_tasks: BackgroundTasks,
    person_image: UploadFile = File(...),
    cloth_image: UploadFile = File(...),
    occasion: str = Form("casual")
):
    print(f"\n[API DEBUG] Received /tryon request. Occasion: {occasion}")
    print(f"[API DEBUG] Person File: {person_image.filename}, Cloth File: {cloth_image.filename}")
    
    # 1. Validation
    if occasion not in VALID_OCCASIONS:
        print(f"[API DEBUG] Validation Failed: Invalid occasion {occasion}")
        raise HTTPException(status_code=400, detail=f"Invalid occasion. Must be one of {VALID_OCCASIONS}")
        
    for file in [person_image, cloth_image]:
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            print(f"[API DEBUG] Validation Failed: extension {ext}")
            raise HTTPException(status_code=400, detail=f"File extension {ext} not allowed.")
        
    # 2. Save files
    uid = uuid.uuid4().hex[:8]
    person_path = UPLOAD_DIR / f"person_{uid}{Path(person_image.filename).suffix}"
    cloth_path = UPLOAD_DIR / f"cloth_{uid}{Path(cloth_image.filename).suffix}"
    
    print(f"[API DEBUG] Saving files to: {UPLOAD_DIR.name}")
    try:
        async with aiofiles.open(person_path, 'wb') as f:
            content = await person_image.read()
            await f.write(content)
        
        async with aiofiles.open(cloth_path, 'wb') as f:
            content = await cloth_image.read()
            await f.write(content)
        print(f"[API DEBUG] Files saved successfully.")
    except Exception as e:
        print(f"[API DEBUG] File Save Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save upload: {e}")

    # 3. Create job record
    try:
        job = await job_store.create("tryon", {
            "person_image": person_image.filename,
            "cloth_image": cloth_image.filename,
            "occasion": occasion
        })
        print(f"[API DEBUG] Job created: {job.job_id}")
    except Exception as e:
        print(f"[API DEBUG] Job Creation Error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job: {e}")
    
    # 4. Launch background task actually executing the ML
    background_tasks.add_task(
        run_pipeline_task, 
        job.job_id, person_path, cloth_path, occasion,
        person_filename=person_image.filename,
        cloth_filename=cloth_image.filename
    )

    print(f"[API DEBUG] Sending instant response to client.")
    return {
        "job_id": job.job_id,
        "status": "queued",
        "message": "Try-on job created. Poll /api/v1/jobs/{job_id} for status.",
        "poll_url": f"/api/v1/jobs/{job.job_id}"
    }
