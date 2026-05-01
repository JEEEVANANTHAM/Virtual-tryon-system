from pathlib import Path
import json
from PIL import Image
import os
import numpy as np

from .body_processor import BodyProcessor
from .body_segmentor import BodySegmentor
from .garment_processor import GarmentProcessor
from .cloth_warper import ClothWarper
from .cloth_compositor import ClothCompositor

class TryOnPipelineV2:
    """
    6-Stage Advanced Virtual Try-On Pipeline.
    Integrates all modules for production-level automated results.
    """
    def __init__(self, mode="analysis"):
        print("Initialing Pipeline V2 Components...")
        self.body_det = BodyProcessor()
        self.segmentor = BodySegmentor()
        self.gar_proc = GarmentProcessor()
        self.warper = ClothWarper()
        self.compositor = ClothCompositor()
        
        self.mode = mode
        self.engine = None
        if mode == "local":
            try:
                from .tryon_engine import TryOnEngine
                self.engine = TryOnEngine()
            except Exception as e:
                print(f"Neural Engine not available: {e}")

    def run(self, person_path, cloth_path, output_dir):
        """
        Executes the full 6-stage pipeline.
        """
        person_path = Path(person_path)
        cloth_path = Path(cloth_path)
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        
        stem = f"{person_path.stem}_{cloth_path.stem}"
        results = {"success": False, "stages": []}

        try:
            # Stage 1: Body Detection
            print(f"-- Stage 1: Body Detection --")
            body_info, landmarks = self.body_det.process(person_path)
            if not body_info:
                raise ValueError("No person detected in image.")
            
            # Stage 2: Segmentation
            print(f"-- Stage 2: Segmentation --")
            seg_res = self.segmentor.segment(person_path)
            self.segmentor.save_masks(seg_res, stem, out_dir)
            
            # Stage 3: Garment Analysis
            print(f"-- Stage 3: Garment Analysis --")
            gar_info = self.gar_proc.process(cloth_path)
            
            # Stage 4: Geometric Warping
            print(f"-- Stage 4: Geometric Warping --")
            cloth_img = Image.open(cloth_path)
            cloth_kp = self.warper.extract_cloth_keypoints(cloth_img)
            target_kp = self.warper.body_kp_to_cloth_targets(body_info, seg_res["image_size"][0], seg_res["image_size"][1])
            
            warped, w_mask = self.warper.warp(cloth_img, cloth_kp, target_kp, seg_res["image_size"][::-1])
            
            warped_path = out_dir / f"{stem}_warped.jpg"
            warped.save(warped_path)
            
            # Stage 5: Cloth Composition
            print(f"-- Stage 5: Visual Composition --")
            person_img = Image.open(person_path)
            composed = self.compositor.compose(
                person_img, warped, w_mask, seg_res["arms_mask"]
            )
            composed_path = out_dir / f"{stem}_composed.jpg"
            composed.save(composed_path)

            # Stage 6: Neural Try-On (Optional fallback)
            final_path = out_dir / f"{stem}_final.jpg"
            if self.engine:
                print(f"-- Stage 6: Neural Synthesis (CatVTON) --")
                # Using upper mask as guide
                mask_path = out_dir / f"{stem}_upper.jpg"
                self.engine.generate(composed_path, cloth_path, mask_path, final_path)
                results["note"] = "Fully synthesized"
            else:
                print(f"-- Stage 6: Fallback to Geometry (No GPU) --")
                composed.save(final_path)
                results["note"] = "Geometrically composed (Fallback)"

            results.update({
                "success": True,
                "output_path": str(final_path),
                "body_info": body_info,
                "garment_info": gar_info,
                "segmentation_stats": {
                    "upper_pixels": int(np.sum(seg_res["upper_mask"] > 0))
                }
            })

        except Exception as e:
            results["error"] = str(e)
            print(f"Pipeline failed: {e}")

        # Save metadata
        with open(out_dir / f"meta_{stem}.json", "w") as f:
            json.dump(results, f, indent=4)
            
        return results
