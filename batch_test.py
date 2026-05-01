import os
from pathlib import Path
from perception_modules.pipeline_manager import TryOnPipeline
import tqdm

def run_batch_test():
    print("\n" + "="*50)
    print("   WEEK 2: BATCH TESTING STARTING")
    print("="*50 + "\n")

    # Initialize Pipeline
    # Set mode="local" for GPU inference, or "analysis" for metadata only
    pipeline = TryOnPipeline(mode="analysis") 

    BASE_DIR = Path(__file__).parent
    PERSON_DIR = BASE_DIR / "data" / "person"
    CLOTH_DIR = BASE_DIR / "data" / "cloth"
    MASK_DIR = BASE_DIR / "data" / "cloth_mask"
    OUTPUT_DIR = BASE_DIR / "data" / "output"

    # Select a source person
    person_images = sorted(list(PERSON_DIR.glob("*.jpg")))
    if not person_images:
        print("Error: No person images found. Run preprocessing first.")
        return
    
    source_person = person_images[0]
    
    # Get all garments
    cloth_images = sorted(list(CLOTH_DIR.glob("*.jpg")))
    print(f"Source Person: {source_person.name}")
    print(f"Total Garments to Process: {len(cloth_images)}\n")

    for cloth in tqdm.tqdm(cloth_images, desc="Processing Batch"):
        mask = MASK_DIR / cloth.name
        if not mask.exists():
            print(f"Skipping {cloth.name}: Mask not found.")
            continue
            
        pipeline.run_automated_tryon(source_person, cloth, mask, OUTPUT_DIR)

    print(f"\nBatch processing complete! Results saved to {OUTPUT_DIR}")

if __name__ == "__main__":
    run_batch_test()
