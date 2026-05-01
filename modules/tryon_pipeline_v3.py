import json
from pathlib import Path
from PIL import Image
import numpy as np
import os

from .body_processor import BodyProcessor
from .body_segmentor import BodySegmentor
from .garment_processor import GarmentProcessor
from .cloth_warper import ClothWarper
from .cloth_compositor import ClothCompositor
from .suitability_analyzer import SuitabilityAnalyzer

class TryOnPipelineV3:
    """
    7-Stage Complete Virtual Try-On Pipeline with Explainable Suitability Analysis.
    """
    def __init__(self, mode="analysis"):
        print("Initializing Pipeline V3 + Suitability Engine...")
        self.body_det = BodyProcessor()
        self.segmentor = BodySegmentor()
        self.gar_proc = GarmentProcessor()
        self.warper = ClothWarper()
        self.compositor = ClothCompositor()
        self.analyzer = SuitabilityAnalyzer()
        
        self.mode = mode
        self.engine = None
        if mode == "local":
            try:
                from .tryon_engine import TryOnEngine
                self.engine = TryOnEngine()
            except ImportError:
                print("TryOnEngine not available: Falling back to geometric composition only.")
            except Exception as e:
                print(f"Neural Engine not available: {e}")

    def run(self, person_path, cloth_path, occasion="casual", output_dir=None):
        """
        Executes the full 7-stage pipeline.
        """
        person_path = Path(person_path)
        cloth_path = Path(cloth_path)
        
        if output_dir is None:
            output_dir = person_path.parent.parent / "output"
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        
        stem = f"{person_path.stem}_{cloth_path.stem}"
        results = {
            "success": False, 
            "output_path": "",
            "occasion": occasion,
            "intermediate_paths": {}
        }

        try:
            # Stage 1: Body Detection
            print(f"-- Stage 1: Body Detection --")
            body_info, landmarks = self.body_det.process(person_path)
            if not body_info:
                raise ValueError("No person detected in image.")
                
            results["body_info"] = body_info
            
            # Stage 2: Segmentation
            print(f"-- Stage 2: Segmentation --")
            seg_res = self.segmentor.segment(person_path)
            self.segmentor.save_masks(seg_res, stem, out_dir)
            
            # Stage 3: Garment Analysis
            print(f"-- Stage 3: Garment Analysis --")
            gar_info = self.gar_proc.process(cloth_path)
            results["garment_info"] = gar_info
            
            # Stage 4: Geometric Warping
            print(f"-- Stage 4: Geometric Warping --")
            cloth_img = Image.open(cloth_path)
            # New structure returns a dict with 'pts', 'type', and 'mask'
            cloth_kp_data = self.warper.extract_cloth_keypoints(cloth_img)
            
            # Detect Garment Type
            garment_type = cloth_kp_data.get("type", "upper")
            print(f"   [Type Detected: {garment_type.upper()}]")
            
            target_kp = self.warper.body_kp_to_cloth_targets(body_info, garment_type)
            
            # Use the full data dict for warping (pre-cleans background now!)
            warped, w_mask = self.warper.warp(cloth_img, cloth_kp_data, target_kp, seg_res["image_size"][::-1])
            
            warped_path = out_dir / f"{stem}_warped.jpg"
            warped.save(warped_path)
            results["intermediate_paths"]["warped"] = str(warped_path)
            
            # Stage 5: Cloth Composition
            print(f"-- Stage 5: Visual Composition --")
            person_img = Image.open(person_path)
            composed = self.compositor.compose(
                person_img, warped, w_mask, seg_res["arms_mask"]
            )
            composed_path = out_dir / f"{stem}_composed.jpg"
            composed.save(composed_path)
            results["intermediate_paths"]["composed"] = str(composed_path)

            # Stage 6: Neural Try-On (CatVTON)
            final_path = out_dir / f"{stem}_final.jpg"
            # Decide which mask to use for Neural Sync (Upper vs Lower)
            target_mask_key = "lower_mask" if garment_type == "lower" else "upper_mask"
            print(f"   [Neural Target: {target_mask_key.upper()}]")
            
            if self.engine:
                print(f"-- Stage 6: Neural Synthesis (CatVTON) --")
                mask_path = out_dir / f"{stem}_{garment_type}.jpg"
                # Extract and save the specific mask
                m_img = Image.fromarray(seg_res[target_mask_key].astype(np.uint8))
                m_img.save(mask_path)
                
                self.engine.generate(composed_path, cloth_path, mask_path, final_path)
            else:
                print(f"-- Stage 6: Fallback to Geometry (No GPU) --")
                composed.save(final_path)

            results["output_path"] = str(final_path)
            results["intermediate_paths"]["final"] = str(final_path)
            
            # Stage 7: Suitability Analysis
            print(f"-- Stage 7: Occasion Suitability Analysis --")
            suitability_res = self.analyzer.analyze(
                final_path, 
                occasion=occasion, 
                upper_mask=seg_res["upper_mask"], 
                body_info=body_info
            )
            
            # Merge results
            results["suitability"] = suitability_res
            results["success"] = True

        except Exception as e:
            results["error"] = str(e)
            print(f"Pipeline V3 failed: {e}")

        # Ensure JSON serialization (convert numpy types)
        def convert_numpy(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_numpy(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy(elem) for elem in obj]
            return obj
            
        clean_results = convert_numpy(results)

        # Save metadata
        json_path = out_dir / f"{stem}_{occasion}_analysis.json"
        with open(json_path, "w") as f:
            json.dump(clean_results, f, indent=4)
            
        print(f"\nCompleted! JSON analysis saved to {json_path.name}")
        return clean_results

    def run_batch(self, person_path, cloth_dir, occasion, n=10):
        results = []
        cloth_dir = Path(cloth_dir)
        clothes = list(cloth_dir.glob("*.jpg"))[:n]
        
        for cloth in clothes:
            res = self.run(person_path, cloth, occasion)
            results.append(res)
            
        return results

if __name__ == "__main__":
    print("Pipeline V3 Demo loaded.")
