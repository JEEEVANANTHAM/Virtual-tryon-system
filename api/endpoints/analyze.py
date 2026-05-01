from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List
import uuid
import aiofiles
from pathlib import Path
import os

from api.config import UPLOAD_DIR, MAX_FILE_SIZE, ALLOWED_EXTENSIONS, VALID_OCCASIONS
from api.dependencies import analyzer_dependency

router = APIRouter()

class RawValues(BaseModel):
    color_v:         Optional[float] = None
    color_s:         Optional[float] = None
    contrast_std:    Optional[float] = None
    lbp_entropy:     Optional[float] = None
    aspect_ratio:    Optional[float] = None
    solidity:        Optional[float] = None
    dominant_colors: Optional[List[str]] = None

class Features(BaseModel):
    color_dominance:       str
    contrast_level:        str
    texture_density:       str
    silhouette_perception: str
    raw_values:            Optional[RawValues] = None

class Explanation(BaseModel):
    short:       str
    medium:      str
    detailed:    str
    suggestions: List[str]

class AnalysisResult(BaseModel):
    verdict:        str
    occasion_score: float
    confidence:     float
    occasion:       str = Field(default="casual")
    features:       Features
    explanation:    Explanation

@router.post("/analyze", response_model=AnalysisResult)
async def analyze_endpoint(
    tryon_image: UploadFile = File(...),
    occasion: str = Form("casual")
):
    if occasion not in VALID_OCCASIONS:
        raise HTTPException(status_code=400, detail=f"Invalid occasion. Must be one of {VALID_OCCASIONS}")

    ext = Path(tryon_image.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"File extension {ext} not allowed.")

    # Save temp file
    uid = uuid.uuid4().hex[:8]
    temp_path = UPLOAD_DIR / f"analyze_{uid}{ext}"
    
    async with aiofiles.open(temp_path, 'wb') as f:
        await f.write(await tryon_image.read())

    # Process
    try:
        analyzer = analyzer_dependency()
        res = analyzer.analyze(str(temp_path), occasion)
        res["occasion"] = occasion
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Cleanup temp file
        if temp_path.exists():
            temp_path.unlink()
