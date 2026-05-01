from pathlib import Path
from .body_processor import BodyProcessor
from .garment_processor import GarmentProcessor
import json

class TryOnPipeline:
    """
    The main controller for the Human Perception-Based Virtual Try-On System.
    Orchestrates the detection, analysis, and synthesis phases.
    """
    def __init__(self, mode="local"):
        self.body_proc = BodyProcessor()
        self.garment_proc = GarmentProcessor()
        
        # Engine is only loaded if mode is local (requires GPU)
        self.mode = mode
        self.engine = None
        if mode == "local":
            try:
                from .tryon_engine import TryOnEngine
                self.engine = TryOnEngine()
            except Exception as e:
                print(f"Warning: Local Engine failed to load: {e}")
                print("Switching to analysis-only mode.")

    def run_automated_tryon(self, person_image_path, cloth_image_path, mask_image_path, output_dir):
        """
        Executes the full pipeline for a single pair.
        """
        person_path = Path(person_image_path)
        cloth_path = Path(cloth_image_path)
        mask_path = Path(mask_image_path)
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        results = {
            "status": "Starting",
            "person": person_path.name,
            "garment": cloth_path.name
        }

        try:
            # 1. Body Detection
            print("Step 1: Detecting Body Keypoints...")
            body_data, _ = self.body_proc.process(person_path)
            results["body_geometry"] = body_data
            
            # 2. Garment Analysis
            print("Step 2: Analyzing Garment Features...")
            garment_data = self.garment_proc.process(cloth_path)
            results["garment_features"] = garment_data

            # 3. Try-On Synthesis
            if self.engine:
                print("Step 3: Running CatVTON Synthesis...")
                output_name = f"result_{person_path.stem}_{cloth_path.stem}.jpg"
                final_out = out_dir / output_name
                
                self.engine.generate(person_path, cloth_path, mask_path, final_out)
                results["output_image"] = str(final_out)
                results["status"] = "Success"
            else:
                results["status"] = "Analysis Complete (Inference Skipped)"
                results["message"] = "GPU Engine not available for local inference."

        except Exception as e:
            results["status"] = "Failed"
            results["error"] = str(e)

        # Save metadata
        meta_path = out_dir / f"meta_{person_path.stem}_{cloth_path.stem}.json"
        with open(meta_path, "w") as f:
            json.dump(results, f, indent=4)

        return results

if __name__ == "__main__":
    # Test Pipeline
    pipeline = TryOnPipeline(mode="analysis") # Force analysis mode for testing without GPU
    BASE = Path(__file__).parent.parent
    
    person = BASE / "data" / "person" / "person_001.jpg"
    cloth = BASE / "data" / "cloth" / "cloth_001.jpg"
    mask = BASE / "data" / "cloth_mask" / "cloth_001.jpg"
    out = BASE / "data" / "output"
    
    if person.exists() and cloth.exists():
        report = pipeline.run_automated_tryon(person, cloth, mask, out)
        print("\nPipeline Execution Report:")
        print(json.dumps(report, indent=4))
    else:
        print("Test data missing. Please run preprocessing first.")
