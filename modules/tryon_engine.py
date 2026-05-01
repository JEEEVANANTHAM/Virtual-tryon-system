import sys
import os
from pathlib import Path
import torch
from PIL import Image

# Add CatVTON repository to path
CATVTON_ROOT = Path(__file__).parent.parent / "models" / "CatV2TON-main" / "CatV2TON-main"
sys.path.insert(0, str(CATVTON_ROOT))

# Now we can import from the repo
from modules.pipeline import V2TONPipeline

class TryOnEngine:
    """
    Wrapper for CatVTON Diffusion Engine.
    Handles loading weights and running image-to-image synthesis.
    """
    def __init__(self, base_model="alibaba-pai/EasyAnimateV4-XL-2-InP", resume_path="zhengchong/CatV2TON"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.weight_dtype = torch.float16 # or torch.float32 for CPU
        
        """
        Subprocess Integration Note: 
        In automated production pipelines, Python’s 'subprocess' module is often used 
        to execute inference as an external script. This ensures isolation and 
        allows passing parameters like --model_path, --person_image, --num_inference_steps.
        """
        print(f"Initializing TryOnEngine on {self.device}...")
        
        # In a real setup, these paths would point to local checkpoints
        # For now, we use the HuggingFace IDs which snapshot_download handles internally in CatVTON
        self.pipeline = V2TONPipeline(
            base_model_path=base_model,
            finetuned_model_path=os.path.join(resume_path, "512-64K") if "/" in resume_path else resume_path,
            torch_dtype=self.weight_dtype,
            device=self.device,
            load_pose=True
        )

    def generate(self, person_path, cloth_path, mask_path, output_path, steps=30):
        """
        Runs the try-on inference.
        """
        person_img = Image.open(person_path).convert("RGB")
        cloth_img = Image.open(cloth_path).convert("RGB")
        mask_img = Image.open(mask_path).convert("RGB")
        
        # Optional: You'd generate densepose here if needed, 
        # but CatVTON's pipeline.image_try_on can handle it or take pose_image=None
        
        print(f"Generating try-on result for {person_path.name} and {cloth_path.name}...")
        
        results = self.pipeline.image_try_on(
            source_image=person_img,
            source_mask=mask_img,
            conditioned_image=cloth_img,
            num_inference_steps=steps,
            guidance_scale=3.5
        )
        
        if results and len(results) > 0:
            results[0].save(output_path)
            return output_path
        return None

if __name__ == "__main__":
    # Test execution (Requires GPU and weights)
    try:
        engine = TryOnEngine()
        BASE = Path(__file__).parent.parent
        person = BASE / "data" / "person" / "person_001.jpg"
        cloth = BASE / "data" / "cloth" / "cloth_001.jpg"
        mask = BASE / "data" / "cloth_mask" / "cloth_001.jpg"
        out = BASE / "data" / "output" / "tryon_test.jpg"
        
        if all(p.exists() for p in [person, cloth, mask]):
            engine.generate(person, cloth, mask, out)
            print(f"Success! Result saved to {out}")
        else:
            print("Missing input files for testing.")
    except Exception as e:
        print(f"Inference Test Skipped or Failed: {e}")
        print("Note: Local inference requires a GPU with 16GB+ VRAM and pre-trained weights.")
